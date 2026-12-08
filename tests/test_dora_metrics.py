import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

import pytest  # noqa: E402
from dora_metrics import by_condition, compute_metrics  # noqa: E402


def ev(commit, deploy, status="success", restore="", condition="full"):
    return {
        "condition": condition,
        "commit_time": commit,
        "deploy_time": deploy,
        "status": status,
        "restore_time": restore,
    }


def test_lead_time_and_failure_rate():
    events = [
        ev("2026-01-01T08:00:00Z", "2026-01-01T10:00:00Z"),  # 2h
        ev("2026-01-02T08:00:00Z", "2026-01-02T12:00:00Z", "failed", "2026-01-02T12:30:00Z"),  # 4h
    ]
    m = compute_metrics(events)
    assert m["lead_time_hours_median"] == 3.0
    assert m["change_failure_rate"] == 0.5
    assert m["time_to_restore_minutes_median"] == 30.0


def test_deployment_frequency_uses_observation_window():
    events = [
        ev("2026-01-01T00:00:00Z", "2026-01-01T01:00:00Z"),
        ev("2026-01-02T00:00:00Z", "2026-01-02T01:00:00Z"),
        ev("2026-01-03T00:00:00Z", "2026-01-03T01:00:00Z"),
    ]
    m = compute_metrics(events)
    # 3 deployments over a 2-day window
    assert m["deployment_frequency_per_day"] == 1.5


def test_no_failures_gives_none_mttr():
    m = compute_metrics([ev("2026-01-01T00:00:00Z", "2026-01-01T01:00:00Z")])
    assert m["change_failure_rate"] == 0.0
    assert m["time_to_restore_minutes_median"] is None


def test_groups_by_condition():
    events = [
        ev("2026-01-01T00:00:00Z", "2026-01-01T02:00:00Z", condition="baseline"),
        ev("2026-01-01T00:00:00Z", "2026-01-01T01:00:00Z", condition="full"),
    ]
    result = by_condition(events)
    assert set(result) == {"baseline", "full"}
    assert result["baseline"]["lead_time_hours_median"] == 2.0


def test_empty_input_raises():
    with pytest.raises(ValueError):
        compute_metrics([])
