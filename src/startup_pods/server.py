"""startup-pods MCP server.

Exposes two tool families:

* Agent swarms — spawn and manage groups of agents and dispatch tasks to them.
* The council  — convene a panel of advisors that deliberates and votes.

Run with:  ``startup-pods``  (stdio transport, the MCP default).
"""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from .council import DEFAULT_COUNCIL, Council
from .models import CouncilMember
from .swarms import SwarmRegistry

mcp = FastMCP("startup-pods")

# Process-wide state. For a single stdio session this is the live registry.
_swarms = SwarmRegistry()
_council = Council()


# ---------------------------------------------------------------------------
# Agent swarm tools
# ---------------------------------------------------------------------------
@mcp.tool()
def create_swarm(name: str, objective: str = "") -> dict:
    """Create a new agent swarm.

    Args:
        name: Human-readable name for the swarm.
        objective: Optional high-level goal the swarm exists to pursue.

    Returns:
        The created swarm, including its generated ``id``.
    """
    return _swarms.create(name=name, objective=objective).to_dict()


@mcp.tool()
def list_swarms() -> list[dict]:
    """List all swarms and their current status."""
    return [s.to_dict() for s in _swarms.list()]


@mcp.tool()
def get_swarm(swarm_id: str) -> dict:
    """Fetch a single swarm by id, including its agents and task history."""
    return _swarms.get(swarm_id).to_dict()


@mcp.tool()
def add_agent(swarm_id: str, name: str, role: str = "generalist") -> dict:
    """Add an agent to a swarm.

    Args:
        swarm_id: Target swarm.
        name: Name for the new agent.
        role: The agent's specialty (e.g. "researcher", "coder", "critic").

    Returns:
        The created agent.
    """
    return _swarms.add_agent(swarm_id, name=name, role=role).to_dict()


@mcp.tool()
def dispatch_task(swarm_id: str, prompt: str) -> dict:
    """Dispatch a task to every agent in a swarm and collect their results.

    Args:
        swarm_id: Target swarm. Must have at least one agent.
        prompt: The task to fan out across the swarm.

    Returns:
        The completed task with one result per agent.
    """
    return _swarms.dispatch(swarm_id, prompt=prompt).to_dict()


@mcp.tool()
def terminate_swarm(swarm_id: str) -> dict:
    """Terminate a swarm and take all of its agents offline."""
    return _swarms.terminate(swarm_id).to_dict()


# ---------------------------------------------------------------------------
# Council tools
# ---------------------------------------------------------------------------
@mcp.tool()
def council_roster() -> list[dict]:
    """Show the current council members and their perspectives."""
    return [m.to_dict() for m in _council.roster()]


@mcp.tool()
def set_council(members: list[dict]) -> list[dict]:
    """Replace the council roster.

    Args:
        members: A list of ``{"name", "perspective", "weight"?}`` objects.

    Returns:
        The new roster.
    """
    global _council
    parsed = [
        CouncilMember(
            name=m["name"],
            perspective=m.get("perspective", ""),
            weight=float(m.get("weight", 1.0)),
        )
        for m in members
    ]
    _council = Council(members=parsed or list(DEFAULT_COUNCIL), quorum=_council.quorum)
    return [m.to_dict() for m in _council.roster()]


@mcp.tool()
def council_deliberate(question: str) -> dict:
    """Convene the council to deliberate and vote on a question.

    Each member casts a weighted vote (aye / nay / abstain) with a rationale.
    Votes are tallied against the council's quorum to produce a verdict
    (``passed``, ``rejected``, ``tied``, or ``no_consensus``).

    Args:
        question: The proposition or decision to put before the council.

    Returns:
        The full deliberation result: verdict, tally, and every ballot.
    """
    return _council.deliberate(question)


def main() -> None:
    """Console-script entry point. Serves over stdio."""
    mcp.run()


if __name__ == "__main__":
    main()
