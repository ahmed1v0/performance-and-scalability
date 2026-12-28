#!/usr/bin/env python3
"""Evaluate paired independent open-loop benchmark runs from recorded JSON."""
import argparse
import json
import math
import sys
from pathlib import Path

from compare_metrics import at_most, compare, count, number, object_value, read_json, require, validate_gates, validate_run


def nonempty_string(value, label):
    require(isinstance(value, str) and value.strip(), f"{label} must be a nonempty string")
    return value


def percent(value, label):
    value = number(value, label)
    require(value <= 100, f"{label} must be <= 100")
    return value


def run_accounting(run, label):
    workload, started, errors, _ = validate_run(run, label, allow_zero_samples=True)
    run_id = nonempty_string(run.get("run_id"), f"{label}.run_id")
    build_id = nonempty_string(run.get("build_id"), f"{label}.build_id")
    require(workload.get("arrival_model") == "open-loop", f"{label} must declare open-loop arrival_model")
    offered = count(run.get("offered_count"), f"{label}.offered_count")
    dropped = count(run.get("dropped_count"), f"{label}.dropped_count")
    require(offered == started + dropped and offered > 0, f"{label}: offered must equal started + dropped")
    duration = workload["duration_seconds"]
    target_rate = workload["arrival_rate_per_second"]
    offered_rate = offered / duration
    started_rate = started / duration
    successful_rate = (started - errors) / duration
    deviation = abs(offered_rate - target_rate) / target_rate * 100
    require(
        all(math.isfinite(v) for v in (offered_rate, started_rate, successful_rate, deviation)),
        f"{label} accounting overflow",
    )
    return {
        "run_id": run_id, "build_id": build_id, "workload": workload,
        "offered_count": offered, "started_count": started, "error_count": errors,
        "dropped_count": dropped, "successful_count": started - errors,
        "offered_rate_per_second": offered_rate, "started_rate_per_second": started_rate,
        "successful_rate_per_second": successful_rate, "offered_rate_deviation_pct": deviation,
        "drop_rate_pct": dropped / offered * 100,
        "started_error_rate_pct": errors / started * 100 if started else None,
        "overall_unsuccessful_pct": (dropped + errors) / offered * 100,
    }


def compare_campaign(campaign, gates):
    object_value(campaign, "campaign")
    object_value(gates, "campaign gates")
    pairs = campaign.get("pairs")
    require(isinstance(pairs, list) and bool(pairs), "campaign.pairs must be a nonempty array")
    minimum_pairs = count(gates.get("min_pairs"), "min_pairs")
    require(minimum_pairs >= 2, "min_pairs must be >= 2")
    max_deviation = percent(gates.get("max_offered_rate_deviation_pct"), "max_offered_rate_deviation_pct")
    max_drop = percent(gates.get("max_drop_rate_pct"), "max_drop_rate_pct")
    max_drop_increase = percent(gates.get("max_drop_rate_increase_pp"), "max_drop_rate_increase_pp")
    max_unsuccessful = percent(gates.get("max_overall_unsuccessful_pct"), "max_overall_unsuccessful_pct")
    min_success = number(gates.get("min_successful_rate_per_second"), "min_successful_rate_per_second")
    require(min_success > 0, "min_successful_rate_per_second must be positive")
    max_rate_regression = percent(gates.get("max_successful_rate_regression_pct"), "max_successful_rate_regression_pct")
    metric_gates = object_value(gates.get("run_gates"), "run_gates")
    validate_gates(metric_gates)
    pair_ids = set()
    run_ids = set()
    baseline_build = candidate_build = expected_workload = None
    results = []

    for i, pair in enumerate(pairs):
        label = f"pairs[{i}]"
        object_value(pair, label)
        pair_id = nonempty_string(pair.get("pair_id"), f"{label}.pair_id")
        require(pair_id not in pair_ids, f"duplicate pair_id {pair_id}")
        pair_ids.add(pair_id)
        order = pair.get("order")
        require(order in ("baseline-first", "candidate-first"), f"{label}.order must record execution order")
        baseline = pair.get("baseline")
        candidate = pair.get("candidate")
        before = run_accounting(baseline, f"{label}.baseline")
        after = run_accounting(candidate, f"{label}.candidate")
        for run in (before, after):
            require(run["run_id"] not in run_ids, f"duplicate run_id {run['run_id']}")
            run_ids.add(run["run_id"])
        if expected_workload is None:
            expected_workload = before["workload"]
            baseline_build = before["build_id"]
            candidate_build = after["build_id"]
            require(baseline_build != candidate_build, "baseline and candidate build IDs must differ")
        require(
            before["workload"] == after["workload"] == expected_workload,
            "all campaign runs must have identical workload metadata",
        )
        require(
            before["build_id"] == baseline_build and after["build_id"] == candidate_build,
            "build IDs must remain consistent across pairs",
        )
        if before["started_count"] == 0 or after["started_count"] == 0:
            # Genuine all-dropped runs have no request latency or started-error rate.
            # Retain the failed pair rather than fabricate zero latency or discard it.
            metrics = {
                "passed": False,
                "unverified": True,
                "reason": "zero started attempts: request metric comparison undefined",
                "checks": {"minimum_samples": False},
            }
        else:
            metrics = compare(baseline, candidate, metric_gates)
        before_rate = before["successful_rate_per_second"]
        after_rate = after["successful_rate_per_second"]
        regression = (before_rate - after_rate) / before_rate * 100 if before_rate else None
        require(regression is None or math.isfinite(regression), "successful rate regression overflow")
        checks = {
            "offered_rate_comparable": all(
                at_most(run["offered_rate_deviation_pct"], max_deviation) for run in (before, after)
            ),
            "candidate_drop_rate": at_most(after["drop_rate_pct"], max_drop),
            "drop_rate_increase": at_most(after["drop_rate_pct"] - before["drop_rate_pct"], max_drop_increase),
            "overall_unsuccessful": at_most(after["overall_unsuccessful_pct"], max_unsuccessful),
            "minimum_successful_rate": at_most(min_success, after_rate),
            "successful_rate_regression": at_most(regression, max_rate_regression) if regression is not None else after_rate >= before_rate,
            "run_metric_gates": metrics["passed"],
        }
        results.append({
            "pair_id": pair_id, "order": order, "baseline": before, "candidate": after,
            "successful_rate_regression_pct": regression, "checks": checks, "metrics": metrics,
            "passed": all(checks.values()),
        })

    sufficient = len(results) >= minimum_pairs
    return {
        "passed": sufficient and all(pair["passed"] for pair in results),
        "workload": expected_workload, "baseline_build": baseline_build, "candidate_build": candidate_build,
        "pair_count": len(results), "minimum_pairs": minimum_pairs, "sufficient_pairs": sufficient,
        "passed_pairs": sum(pair["passed"] for pair in results),
        "worst_candidate_drop_rate_pct": max(pair["candidate"]["drop_rate_pct"] for pair in results),
        "worst_candidate_unsuccessful_pct": max(pair["candidate"]["overall_unsuccessful_pct"] for pair in results),
        "minimum_candidate_successful_rate_per_second": min(pair["candidate"]["successful_rate_per_second"] for pair in results),
        "pairs": results,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("campaign", type=Path)
    parser.add_argument("gates", type=Path)
    args = parser.parse_args(argv)
    try:
        result = compare_campaign(read_json(args.campaign), read_json(args.gates))
        print(json.dumps(result, indent=2, allow_nan=False))
        return 0 if result["passed"] else 1
    except (OSError, ValueError, OverflowError) as exc:
        print(f"Invalid campaign: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
