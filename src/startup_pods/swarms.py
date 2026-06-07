"""In-memory swarm registry and orchestration logic.

This module owns the lifecycle of agent swarms: creating them, adding agents,
dispatching tasks across every agent in a swarm, and tearing them down.

Actual agent execution is intentionally pluggable. ``_run_agent`` is the single
seam where a real LLM / agent backend would be wired in; by default it returns a
deterministic placeholder so the orchestration layer is fully testable without
external dependencies.
"""

from __future__ import annotations

from typing import Callable

from .models import Agent, AgentStatus, Swarm, SwarmStatus, Task, TaskStatus

# A runner takes (agent, prompt) and returns the agent's response text.
AgentRunner = Callable[[Agent, str], str]


def _default_runner(agent: Agent, prompt: str) -> str:
    return f"[{agent.role}:{agent.name}] acknowledged task: {prompt}"


class SwarmRegistry:
    """Holds swarms in memory and drives their lifecycle."""

    def __init__(self, runner: AgentRunner | None = None) -> None:
        self._swarms: dict[str, Swarm] = {}
        self._runner: AgentRunner = runner or _default_runner

    # -- lifecycle ---------------------------------------------------------
    def create(self, name: str, objective: str = "") -> Swarm:
        swarm = Swarm(name=name, objective=objective)
        self._swarms[swarm.id] = swarm
        return swarm

    def get(self, swarm_id: str) -> Swarm:
        try:
            return self._swarms[swarm_id]
        except KeyError:
            raise KeyError(f"unknown swarm: {swarm_id}") from None

    def list(self) -> list[Swarm]:
        return list(self._swarms.values())

    def terminate(self, swarm_id: str) -> Swarm:
        swarm = self.get(swarm_id)
        swarm.status = SwarmStatus.TERMINATED
        for agent in swarm.agents:
            agent.status = AgentStatus.OFFLINE
        return swarm

    # -- membership --------------------------------------------------------
    def add_agent(self, swarm_id: str, name: str, role: str = "generalist") -> Agent:
        swarm = self.get(swarm_id)
        if swarm.status is SwarmStatus.TERMINATED:
            raise ValueError(f"swarm {swarm_id} is terminated")
        agent = Agent(name=name, role=role)
        swarm.agents.append(agent)
        if swarm.status is SwarmStatus.FORMING:
            swarm.status = SwarmStatus.ACTIVE
        return agent

    # -- work --------------------------------------------------------------
    def dispatch(self, swarm_id: str, prompt: str) -> Task:
        """Fan a task out to every agent in the swarm and collect results."""
        swarm = self.get(swarm_id)
        if swarm.status is SwarmStatus.TERMINATED:
            raise ValueError(f"swarm {swarm_id} is terminated")
        if not swarm.agents:
            raise ValueError(f"swarm {swarm_id} has no agents to dispatch to")

        task = Task(prompt=prompt, status=TaskStatus.DISPATCHED)
        for agent in swarm.agents:
            agent.status = AgentStatus.BUSY
            task.results[agent.id] = self._runner(agent, prompt)
            agent.status = AgentStatus.IDLE
        task.status = TaskStatus.COMPLETE
        swarm.tasks.append(task)
        return task
