"""A removal test reports PASSED only when every preservation property was checked (history sweep DR-G9-013)."""

from swizzle.production.removal_testing import PropertyResult, RemovalProperty, RemovalTest


def _check(result):
    return lambda before, after: result


def _every(result):
    return {prop: _check(result) for prop in RemovalProperty}


def _run(checks):
    return RemovalTest("prop-1", {}, {}, property_checks=checks).run()


def test_every_property_passing_is_passed():
    assert _run(_every(PropertyResult.PASSED)).overall == "PASSED"


def test_one_untested_property_keeps_the_result_from_passed():
    checks = _every(PropertyResult.PASSED)
    del checks[RemovalProperty.AUTHORIZATION_PRESERVATION]
    result = _run(checks)
    assert result.overall == "UNKNOWN"
    assert result.details["unresolved"] == ["authorization_preservation"]


def test_one_broken_check_keeps_the_result_from_passed():
    checks = _every(PropertyResult.PASSED)

    def broken(before, after):
        raise RuntimeError("check crashed")

    checks[RemovalProperty.SECURITY_PROPERTY_PRESERVATION] = broken
    assert _run(checks).overall == "UNKNOWN"


def test_a_single_pass_with_nothing_else_checked_is_not_passed():
    assert _run({RemovalProperty.BEHAVIOR_PRESERVATION: _check(PropertyResult.PASSED)}).overall == "UNKNOWN"


def test_not_applicable_may_stand_beside_passed():
    checks = _every(PropertyResult.PASSED)
    checks[RemovalProperty.CNS_BOUNDARY_PRESERVATION] = _check(PropertyResult.NOT_APPLICABLE)
    assert _run(checks).overall == "PASSED"


def test_a_failure_still_wins_over_unchecked_properties():
    assert _run({RemovalProperty.BEHAVIOR_PRESERVATION: _check(PropertyResult.FAILED)}).overall == "FAILED"


def test_nothing_checked_is_unknown():
    assert _run({}).overall == "UNKNOWN"
