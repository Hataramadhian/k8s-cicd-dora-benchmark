#!/usr/bin/env python3
"""Compute the four DORA metrics from a CSV of deployment events.

Input CSV columns (ISO-8601 timestamps, UTC):
    condition      pipeline condition label (baseline | partial | full)
    commit_time    when the change was committed
    deploy_time    when the change reached the cluster
    status         success | failed
    restore_time   when service was restored (only for failed deployments; may be empty)

Usage:
    python scripts/dora_metrics.py data/sample_events.csv
    python scripts/dora_metrics.py data/sample_events.csv --json
"""
import argparse
import csv
import json
import statistics
from collections import defaultdict
from datetime import datetime


def parse_ts(value):
    return datetime.fromisoformat(value.strip().replace("Z", "+00:00"))


def load_events(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def compute_metrics(events):
    """Return a dict of DORA metrics for one list of events."""
    if not events:
        raise ValueError("no events to analyse")

    deploys = [parse_ts(e["deploy_time"]) for e in events]
    window_days = max((max(deploys) - min(deploys)).total_seconds() / 86400, 1.0)

    lead_times = [
        (parse_ts(e["deploy_time"]) - parse_ts(e["commit_time"])).total_seconds() / 3600
        for e in events
    ]

    failed = [e for e in events if e["status"].strip().lower() == "failed"]

    restore_times = [
        (parse_ts(e["restore_time"]) - parse_ts(e["deploy_time"])).total_seconds() / 60
        for e in failed
        if e.get("restore_time", "").strip()
    ]

    return {
        "deployments": len(events),
        "deployment_frequency_per_day": round(len(events) / window_days, 3),
        "lead_time_hours_median": round(statistics.median(lead_times), 3),
        "change_failure_rate": round(len(failed) / len(events), 3),
        "time_to_restore_minutes_median": (
            round(statistics.median(restore_times), 3) if restore_times else None
        ),
    }


def by_condition(events):
    groups = defaultdict(list)
    for e in events:
        groups[e["condition"]].append(e)
    return {name: compute_metrics(rows) for name, rows in sorted(groups.items())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path")
    parser.add_argument("--json", action="store_true", help="print JSON instead of a table")
    args = parser.parse_args()

    results = by_condition(load_events(args.csv_path))

    if args.json:
        print(json.dumps(results, indent=2))
        return

    header = f"{'condition':<10} {'deploys':>7} {'freq/day':>9} {'lead(h)':>8} {'CFR':>6} {'MTTR(min)':>10}"
    print(header)
    print("-" * len(header))
    for name, m in results.items():
        mttr = m["time_to_restore_minutes_median"]
        print(
            f"{name:<10} {m['deployments']:>7} {m['deployment_frequency_per_day']:>9} "
            f"{m['lead_time_hours_median']:>8} {m['change_failure_rate']:>6} "
            f"{'n/a' if mttr is None else mttr:>10}"
        )


if __name__ == "__main__":
    main()
