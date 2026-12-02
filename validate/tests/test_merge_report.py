import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from merge_report import _resolve_hours


def test_resolve_hours_averages_estimates():
    proc = {"hours_per_month_estimates": [2.0, 3.0, 4.0]}
    _resolve_hours(proc)
    assert proc["hours_per_month"] == 3.0


def test_resolve_hours_rounds_to_one_decimal():
    proc = {"hours_per_month_estimates": [1.0, 2.0]}
    _resolve_hours(proc)
    assert proc["hours_per_month"] == 1.5


def test_resolve_hours_single_estimate():
    proc = {"hours_per_month_estimates": [7.3]}
    _resolve_hours(proc)
    assert proc["hours_per_month"] == 7.3


def test_resolve_hours_pops_estimates_key():
    proc = {"hours_per_month_estimates": [2.0, 4.0]}
    _resolve_hours(proc)
    assert "hours_per_month_estimates" not in proc


def test_resolve_hours_legacy_format_unchanged():
    proc = {"hours_per_month": 5.5}
    _resolve_hours(proc)
    assert proc["hours_per_month"] == 5.5


def test_resolve_hours_legacy_no_new_key():
    proc = {"hours_per_month": 5.5}
    _resolve_hours(proc)
    assert "hours_per_month_estimates" not in proc
