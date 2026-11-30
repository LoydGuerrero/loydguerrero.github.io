#!/usr/bin/env python3
"""Analyze an explicitly synthetic connectivity snapshot; no network access."""

import argparse
import json
import sys
from pathlib import Path


ALLOWED = {
    "uplink": {"up", "down", "unknown"},
    "address": {"assigned", "missing", "unknown"},
    "gateway": {"reachable", "unreachable", "unknown"},
    "internet": {"reachable", "unreachable", "unknown"},
    "telemetry": {"fresh", "stale", "disconnected", "unknown"},
}


def load_snapshot(path):
    with Path(path).open(encoding="utf-8") as handle:
        snapshot = json.load(handle)

    if snapshot.get("sample_data") is not True:
        raise ValueError("This portfolio demo accepts only fixtures marked sample_data: true.")

    checks = snapshot.get("checks")
    if not isinstance(checks, dict):
        raise ValueError("The snapshot must contain a checks object.")

    for name, values in ALLOWED.items():
        value = checks.get(name, "unknown")
        if value not in values:
            allowed = ", ".join(sorted(values))
            raise ValueError(f"Invalid value for {name}: {value!r}. Allowed: {allowed}.")

    age = snapshot.get("telemetry_age_seconds", 0)
    threshold = snapshot.get("telemetry_stale_after_seconds", 120)
    if not isinstance(age, int) or age < 0:
        raise ValueError("telemetry_age_seconds must be a non-negative integer.")
    if not isinstance(threshold, int) or threshold < 1:
        raise ValueError("telemetry_stale_after_seconds must be a positive integer.")

    if age > threshold and checks.get("telemetry") == "fresh":
        checks["telemetry"] = "stale"

    return snapshot


def analyze(snapshot):
    checks = snapshot["checks"]
    rows = []
    next_step = "All listed checks look healthy; continue with application-level validation."

    stages = (
        ("uplink", "Uplink", "up", "Check the local wireless or wired uplink."),
        ("address", "Address", "assigned", "Check address assignment and interface configuration."),
        ("gateway", "Gateway", "reachable", "Inspect the local path to the upstream gateway."),
        ("internet", "Internet", "reachable", "Inspect upstream routing and internet reachability."),
    )

    for key, label, healthy_value, advice in stages:
        value = checks.get(key, "unknown")
        ok = value == healthy_value
        rows.append((label, value, ok))
        if not ok and next_step.startswith("All listed"):
            next_step = advice

    telemetry = checks.get("telemetry", "unknown")
    age = snapshot.get("telemetry_age_seconds", 0)
    threshold = snapshot.get("telemetry_stale_after_seconds", 120)
    telemetry_ok = telemetry == "fresh" and age <= threshold
    telemetry_value = telemetry
    if telemetry == "fresh" and age > threshold:
        telemetry_value = "stale"
    if telemetry == "stale" and age:
        telemetry_value = f"stale ({age}s; threshold {threshold}s)"
    rows.append(("Telemetry", telemetry_value, telemetry_ok))

    if not telemetry_ok and next_step.startswith("All listed"):
        next_step = "Check telemetry freshness after confirming the network path."

    return rows, next_step


def main():
    parser = argparse.ArgumentParser(
        description="Analyze a synthetic connectivity snapshot without contacting a device."
    )
    parser.add_argument("snapshot", type=Path, help="Path to a JSON fixture marked sample_data=true.")
    args = parser.parse_args()

    try:
        snapshot = load_snapshot(args.snapshot)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"Cannot read snapshot: {exc}", file=sys.stderr)
        return 2

    rows, next_step = analyze(snapshot)
    print("Connected Device Diagnostics")
    print(f"Sample: {snapshot.get('label', 'synthetic')}")
    print()
    for label, value, ok in rows:
        mark = "OK" if ok else "WARN"
        print(f"[{mark:<4}] {label}: {value}")
    print()
    print(f"Next check: {next_step}")
    print("Note: these are troubleshooting hints, not an automatic root-cause verdict.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
