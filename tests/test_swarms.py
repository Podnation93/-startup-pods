import pytest

from startup_pods.models import AgentStatus, SwarmStatus, TaskStatus
from startup_pods.swarms import SwarmRegistry


def test_create_and_get_swarm():
    reg = SwarmRegistry()
    swarm = reg.create("alpha", objective="build the thing")
    assert swarm.status is SwarmStatus.FORMING
    assert reg.get(swarm.id) is swarm
    assert swarm.objective == "build the thing"


def test_add_agent_activates_swarm():
    reg = SwarmRegistry()
    swarm = reg.create("alpha")
    agent = reg.add_agent(swarm.id, "scout", role="researcher")
    assert agent.role == "researcher"
    assert swarm.status is SwarmStatus.ACTIVE
    assert swarm.agents == [agent]


def test_dispatch_fans_out_to_all_agents():
    reg = SwarmRegistry(runner=lambda a, p: f"{a.name}:{p}")
    swarm = reg.create("alpha")
    reg.add_agent(swarm.id, "a")
    reg.add_agent(swarm.id, "b")
    task = reg.dispatch(swarm.id, "find leads")
    assert task.status is TaskStatus.COMPLETE
    assert sorted(task.results.values()) == ["a:find leads", "b:find leads"]
    assert all(ag.status is AgentStatus.IDLE for ag in swarm.agents)


def test_dispatch_requires_agents():
    reg = SwarmRegistry()
    swarm = reg.create("alpha")
    with pytest.raises(ValueError):
        reg.dispatch(swarm.id, "do work")


def test_terminate_takes_agents_offline():
    reg = SwarmRegistry()
    swarm = reg.create("alpha")
    reg.add_agent(swarm.id, "a")
    reg.terminate(swarm.id)
    assert swarm.status is SwarmStatus.TERMINATED
    assert all(ag.status is AgentStatus.OFFLINE for ag in swarm.agents)
    with pytest.raises(ValueError):
        reg.add_agent(swarm.id, "b")


def test_unknown_swarm_raises():
    reg = SwarmRegistry()
    with pytest.raises(KeyError):
        reg.get("nope")
