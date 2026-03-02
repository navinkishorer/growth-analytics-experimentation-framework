from src.metrics import (
    absolute_lift,
    confidence_interval_diff,
    conversion_rate,
    guardrail_delta,
    pooled_standard_error,
    relative_lift,
    two_sided_p_value,
    z_score,
)


def test_conversion_rate():
    assert conversion_rate(20, 100) == 0.2


def test_relative_lift():
    assert round(relative_lift(0.20, 0.24), 4) == 0.2


def test_absolute_lift():
    assert absolute_lift(0.20, 0.24) == 0.04


def test_pooled_standard_error_positive():
    assert pooled_standard_error(50, 200, 60, 200) > 0


def test_z_score_direction_positive():
    assert z_score(20, 100, 30, 100) > 0


def test_two_sided_p_value_range():
    p = two_sided_p_value(1.96)
    assert 0 <= p <= 1


def test_confidence_interval_contains_diff():
    low, high = confidence_interval_diff(20, 100, 30, 100)
    diff = conversion_rate(30, 100) - conversion_rate(20, 100)
    assert low <= diff <= high


def test_guardrail_delta():
    assert round(guardrail_delta(0.05, 0.06), 4) == 0.2
