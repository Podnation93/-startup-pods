"""The council: a panel of advisors that deliberates and votes on a question.

A deliberation collects one ballot per member, each carrying a vote
(aye / nay / abstain) and a rationale. Votes are weighted, tallied, and reduced
to a verdict against a configurable quorum.

As with swarms, the seam where a real LLM would form each member's opinion is a
single function (``_default_voter``). The tally / quorum / verdict math is real
so the decision logic is deterministic and testable.
"""

from __future__ import annotations

from typing import Callable

from .models import Ballot, CouncilMember, Vote

# A voter takes (member, question) and returns (vote, rationale).
Voter = Callable[[CouncilMember, str], tuple[Vote, str]]


# A reasonable default roster covering common decision lenses.
DEFAULT_COUNCIL: list[CouncilMember] = [
    CouncilMember("Builder", "ship value fast; bias to action", weight=1.0),
    CouncilMember("Skeptic", "find the failure modes and risks", weight=1.0),
    CouncilMember("Steward", "protect users, ethics, and long-term trust", weight=1.0),
    CouncilMember("Economist", "weigh cost, ROI, and opportunity", weight=1.0),
]


def _default_voter(member: CouncilMember, question: str) -> tuple[Vote, str]:
    return Vote.ABSTAIN, f"{member.name} ({member.perspective}) has no opinion wired in."


class Council:
    """A weighted deliberative body."""

    def __init__(
        self,
        members: list[CouncilMember] | None = None,
        voter: Voter | None = None,
        quorum: float = 0.5,
    ) -> None:
        self.members = list(members) if members else list(DEFAULT_COUNCIL)
        self._voter: Voter = voter or _default_voter
        self.quorum = quorum

    def roster(self) -> list[CouncilMember]:
        return list(self.members)

    def deliberate(self, question: str) -> dict:
        """Collect ballots, tally weighted votes, and return a verdict."""
        if not self.members:
            raise ValueError("council has no members")

        ballots: list[Ballot] = []
        for member in self.members:
            vote, rationale = self._voter(member, question)
            ballots.append(Ballot(member=member.name, vote=vote, rationale=rationale))

        weight = {m.name: m.weight for m in self.members}
        aye = sum(weight[b.member] for b in ballots if b.vote is Vote.AYE)
        nay = sum(weight[b.member] for b in ballots if b.vote is Vote.NAY)
        abstain = sum(weight[b.member] for b in ballots if b.vote is Vote.ABSTAIN)
        cast = aye + nay  # abstentions do not count toward the threshold

        if cast == 0:
            verdict = "no_consensus"
        elif aye / cast > self.quorum:
            verdict = "passed"
        elif nay / cast > self.quorum:
            verdict = "rejected"
        else:
            verdict = "tied"

        return {
            "question": question,
            "verdict": verdict,
            "quorum": self.quorum,
            "tally": {"aye": aye, "nay": nay, "abstain": abstain},
            "ballots": [b.to_dict() for b in ballots],
        }
