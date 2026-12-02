import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from compute_hours import compute_hours


def test_basic_product():
    assert compute_hours(1.5, 3.0) == 4.5


def test_rounds_to_one_decimal():
    # 1.333... * 3 = 3.999... rounds to 4.0
    assert compute_hours(1.0 / 3, 3.0) == 1.0


def test_fractional_result():
    assert compute_hours(0.5, 3.0) == 1.5


def test_zero_events():
    assert compute_hours(2.0, 0.0) == 0.0


def test_rounding_up():
    # 1.05 * 1 = 1.05 → rounds to 1.1 (banker's rounding may give 1.0 for 1.05 exactly,
    # but 1.06 * 1 = 1.1 unambiguously)
    assert compute_hours(1.06, 1.0) == 1.1
