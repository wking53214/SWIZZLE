"""The decision engine applies nothing without a human unless its policy opts in (history sweep DR-G9-008)."""

from swizzle.integration.decision_engine import DecisionPolicy, get_decision_engine, reset_decision_engine
from swizzle.integration.decision_handlers import setup_decision_handlers
from swizzle.integration.event_system import create_false_positive_event


def _engine():
    reset_decision_engine()
    engine = get_decision_engine()
    setup_decision_handlers()
    return engine


def _low_risk_event():
    return create_false_positive_event("fp-gate", "dated_claim", 0.95, ["generated on"])


def test_a_low_risk_decision_waits_for_a_named_reviewer():
    engine = _engine()
    decision = engine.make_decision(_low_risk_event())
    assert not decision.approved and not decision.executed
    assert engine.approve_decision(decision.id, approved_by="reviewer")
    assert decision.executed and decision.reviewed_by == "reviewer"


def test_auto_apply_still_works_when_the_policy_opts_in():
    engine = _engine()
    engine.policy = DecisionPolicy(allow_auto_apply=True)
    decision = engine.make_decision(_low_risk_event())
    assert decision.approved and decision.approval_reason == "Auto-approved by policy"
    assert decision.executed and decision.reviewed_by is None
    assert decision not in engine.pending_review()
