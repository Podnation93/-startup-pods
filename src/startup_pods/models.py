"""Data models for swarms, agents, and council deliberations."""

from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from enum import Enum


def _new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


class SwarmStatus(str, Enum):
    FORMING = "forming"
    ACTIVE = "active"
    TERMINATED = "terminated"


class AgentStatus(str, Enum):
    IDLE = "idle"
    BUSY = "busy"
    OFFLINE = "offline"


class TaskStatus(str, Enum):
    PENDING = "pending"
    DISPATCHED = "dispatched"
    COMPLETE = "complete"


@dataclass
class Agent:
    name: str
    role: str = "generalist"
    id: str = field(default_factory=lambda: _new_id("agent"))
    status: AgentStatus = AgentStatus.IDLE

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "role": self.role,
            "status": self.status.value,
        }


@dataclass
class Task:
    prompt: str
    id: str = field(default_factory=lambda: _new_id("task"))
    status: TaskStatus = TaskStatus.PENDING
    # agent_id -> result text
    results: dict[str, str] = field(default_factory=dict)
    created_at: float = field(default_factory=time.time)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "prompt": self.prompt,
            "status": self.status.value,
            "results": self.results,
            "created_at": self.created_at,
        }


@dataclass
class Swarm:
    name: str
    objective: str = ""
    id: str = field(default_factory=lambda: _new_id("swarm"))
    status: SwarmStatus = SwarmStatus.FORMING
    agents: list[Agent] = field(default_factory=list)
    tasks: list[Task] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "objective": self.objective,
            "status": self.status.value,
            "agents": [a.to_dict() for a in self.agents],
            "tasks": [t.to_dict() for t in self.tasks],
            "created_at": self.created_at,
        }


class Vote(str, Enum):
    AYE = "aye"
    NAY = "nay"
    ABSTAIN = "abstain"


@dataclass
class CouncilMember:
    name: str
    perspective: str
    weight: float = 1.0

    def to_dict(self) -> dict:
        return {"name": self.name, "perspective": self.perspective, "weight": self.weight}


@dataclass
class Ballot:
    member: str
    vote: Vote
    rationale: str = ""

    def to_dict(self) -> dict:
        return {"member": self.member, "vote": self.vote.value, "rationale": self.rationale}
