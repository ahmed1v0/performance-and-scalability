#!/usr/bin/env python3
"""Compare aggregate performance measurements against explicit regression gates."""
import argparse
import json
import math
import sys
from pathlib import Path

WORKLOAD_KEYS = {
    "id", "environment", "dataset", "duration_seconds", "arrival_rate_per_second",
    "concurrency", "cache_state", "boundary",
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def number(value, label):
    require(
        type(value) in (int, float) and math.isfinite(value) and value >= 0,
        f"{label} must be a finite non-negative number",
    )
    return value


def count(value, label):
    require(type(value) is int and value >= 0, f"{label} must be a non-negative integer")
    return value


def object_value(value, label):
    require(isinstance(value, dict), f"{label} must be an object")
    return value


def at_most(value, threshold):
    """Avoid binary rounding artifacts at an explicitly inclusive boundary."""
    return value <= threshold or math.isclose(value, threshold, rel_tol=1e-12, abs_tol=0.0)


def validate_run(run, label, *, allow_zero_samples=False):
    object_value(run, label)
    workload = object_value(run.get("workload"), f"{label}.workload")
    require(WORKLOAD_KEYS <= workload.keys(), f"{label}.workload lacks required metadata")
    for key in ("id", "environment", "dataset", "cache_state", "boundary"):
        require(isinstance(workload[key], str) and workload[key].strip(), f"{label}.workload.{key} must be nonempty")
    for key in ("duration_seconds", "arrival_rate_per_second", "concurrency"):
        require(number(workload[key], f"{label}.workload.{key}") > 0, f"{label}.workload.{key} must be positive")
    samples = count(run.get("sample_count"), f"{label}.sample_count")
    errors = count(run.get("error_count"), f"{label}.error_count")
    require(errors <= samples and (samples > 0 or allow_zero_samples), f"{label} requires 0 <= errors <= sample count and positive samples for a single-run comparison")
    metrics = object_value(run.get("metrics"), f"{label}.metrics")
    for name, metric in metrics.items():
        object_value(metric, f"{label}.{name}")
        number(metric.get("value"), f"{label}.{name}.value")
        require(isinstance(metric.get("unit"), str) and metric["unit"].strip(), f"{label}.{name} needs a unit")
    return workload, samples, errors, metrics


def validate_gates(gates):
    object_value(gates, "gates")
    min_samples = count(gates.get("min_sample_count"), "min_sample_count")
    require(min_samples > 0, "min_sample_count must be positive")
    error_budget = number(gates.get("max_error_rate_pct"), "max_error_rate_pct")
    error_increase_budget = number(gates.get("max_error_rate_increase_pp"), "max_error_rate_increase_pp")
    require(error_budget <= 100 and error_increase_budget <= 100, "error rate thresholds must be <= 100")
    rules = object_value(gates.get("metrics"), "gates.metrics")
    require(bool(rules), "at least one metric gate is required")

    for name, rule in rules.items():
        object_value(rule, f"gates.{name}")
        unit = rule.get("unit")
        require(isinstance(unit, str) and unit.strip(), f"gate {name} requires unit")
        require(rule.get("direction") in ("lower", "higher"), f"invalid direction for {name}")
        number(rule.get("budget"), f"{name}.budget")
        number(rule.get("max_regression_pct"), f"{name}.max_regression_pct")
    return min_samples, error_budget, error_increase_budget, rules


def compare(baseline, candidate, gates):
    before_workload, before_n, before_errors, before_metrics = validate_run(baseline, "baseline")
    after_workload, after_n, after_errors, after_metrics = validate_run(candidate, "candidate")
    require(before_workload == after_workload, "workload metadata must match exactly")
    min_samples, error_budget, error_increase_budget, rules = validate_gates(gates)

    before_error_rate = before_errors / before_n * 100
    after_error_rate = after_errors / after_n * 100
    error_increase = after_error_rate - before_error_rate
    checks = {
        "minimum_samples": min(before_n, after_n) >= min_samples,
        "absolute_error_rate": at_most(after_error_rate, error_budget),
        "error_rate_increase": at_most(error_increase, error_increase_budget),
    }
    results = {}
    for name, rule in rules.items():
        require(name in before_metrics and name in after_metrics, f"missing required metric {name}")
        unit = rule.get("unit")
        require(before_metrics[name]["unit"] == after_metrics[name]["unit"] == unit, f"unit mismatch for {name}")
        direction = rule.get("direction")
        budget = rule["budget"]
        tolerance = rule["max_regression_pct"]
        before = before_metrics[name]["value"]
        after = after_metrics[name]["value"]
        delta = after - before
        worse_delta = delta if direction == "lower" else -delta
        regression = worse_delta / before * 100 if before else None
        require(regression is None or math.isfinite(regression), f"percentage overflow for {name}")
        regression_pass = at_most(regression, tolerance) if regression is not None else worse_delta <= 0
        budget_pass = after <= budget if direction == "lower" else after >= budget
        results[name] = {
            "unit": unit, "baseline": before, "candidate": after, "delta": delta,
            "regression_pct": regression, "budget": budget, "direction": direction,
            "max_regression_pct": tolerance, "budget_pass": budget_pass,
            "regression_pass": regression_pass, "passed": budget_pass and regression_pass,
        }

    return {
        "passed": all(checks.values()) and all(item["passed"] for item in results.values()),
        "workload": before_workload,
        "sample_count": {"baseline": before_n, "candidate": after_n, "minimum": min_samples},
        "error_rate_pct": {"baseline": before_error_rate, "candidate": after_error_rate, "maximum": error_budget},
        "error_rate_increase_pp": {"actual": error_increase, "maximum": error_increase_budget},
        "checks": checks,
        "metrics": results,
    }


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON key {key}")
        result[key] = value
    return result


def invalid_constant(token):
    raise ValueError(f"invalid JSON numeric constant {token}")


def read_json(path):
    return json.loads(
        path.read_text(encoding="utf-8"),
        object_pairs_hook=unique_object,
        parse_constant=invalid_constant,
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("baseline", "candidate", "gates"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args(argv)
    try:
        data = [read_json(path) for path in (args.baseline, args.candidate, args.gates)]
        result = compare(*data)
        print(json.dumps(result, indent=2, allow_nan=False))
        return 0 if result["passed"] else 1
    except (OSError, ValueError, OverflowError) as exc:
        print(f"Invalid comparison: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
