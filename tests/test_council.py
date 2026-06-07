from startup_pods.council import Council
from startup_pods.models import CouncilMember, Vote


def _members():
    return [
        CouncilMember("A", "p", weight=1.0),
        CouncilMember("B", "p", weight=1.0),
        CouncilMember("C", "p", weight=2.0),
    ]


def test_passed_when_weighted_ayes_exceed_quorum():
    def voter(member, q):
        return (Vote.AYE, "yes") if member.name in {"A", "C"} else (Vote.NAY, "no")

    council = Council(members=_members(), voter=voter, quorum=0.5)
    result = council.deliberate("ship it?")
    # aye weight = 1 (A) + 2 (C) = 3, nay = 1 (B); 3/4 > 0.5
    assert result["verdict"] == "passed"
    assert result["tally"] == {"aye": 3.0, "nay": 1.0, "abstain": 0.0}
    assert len(result["ballots"]) == 3


def test_rejected_when_nays_dominate():
    council = Council(members=_members(), voter=lambda m, q: (Vote.NAY, "no"), quorum=0.5)
    assert council.deliberate("ship it?")["verdict"] == "rejected"


def test_abstentions_yield_no_consensus():
    council = Council(members=_members(), voter=lambda m, q: (Vote.ABSTAIN, ""), quorum=0.5)
    result = council.deliberate("ship it?")
    assert result["verdict"] == "no_consensus"
    assert result["tally"]["abstain"] == 4.0


def test_tie_is_reported():
    def voter(member, q):
        return (Vote.AYE, "y") if member.name in {"A", "B"} else (Vote.NAY, "n")

    # aye = 2 (A,B), nay = 2 (C); 2/4 == 0.5 which is not > quorum either way
    council = Council(members=_members(), voter=voter, quorum=0.5)
    assert council.deliberate("ship it?")["verdict"] == "tied"


def test_default_roster_present():
    council = Council()
    assert len(council.roster()) == 4
