#!/usr/bin/env python3
"""Offline tests for the metric gate evaluator; uses the standard library."""
import copy
import contextlib
import io
import json
import tempfile
from pathlib import Path
import unittest
from compare_metrics import compare, main


def fixture():
    run = {
        "workload": {
            "id": "read", "environment": "isolated", "dataset": "seed-1",
            "duration_seconds": 100, "arrival_rate_per_second": 10, "concurrency": 5,
            "cache_state": "warm", "boundary": "HTTP",
        },
        "sample_count": 1000, "error_count": 5,
        "metrics": {"p95": {"value": 200, "unit": "ms"}, "rps": {"value": 10, "unit": "requests/s"}},
    }
    gates = {
        "min_sample_count": 500, "max_error_rate_pct": 1, "max_error_rate_increase_pp": 0.2,
        "metrics": {
            "p95": {"unit": "ms", "direction": "lower", "budget": 220, "max_regression_pct": 5},
            "rps": {"unit": "requests/s", "direction": "higher", "budget": 9, "max_regression_pct": 5},
        },
    }
    return run, copy.deepcopy(run), gates


class MetricGateTests(unittest.TestCase):
    def test_improvement_passes(self):
        base, candidate, gates = fixture()
        candidate["metrics"]["p95"]["value"] = 170
        candidate["metrics"]["rps"]["value"] = 11
        self.assertTrue(compare(base, candidate, gates)["passed"])

    def test_latency_regression_fails_relative_gate(self):
        base, candidate, gates = fixture()
        candidate["metrics"]["p95"]["value"] = 215
        self.assertFalse(compare(base, candidate, gates)["metrics"]["p95"]["regression_pass"])

    def test_absolute_budget_fails_even_without_regression(self):
        base, candidate, gates = fixture()
        gates["metrics"]["p95"]["budget"] = 190
        self.assertFalse(compare(base, candidate, gates)["passed"])

    def test_lost_throughput_blocks_faster_latency(self):
        base, candidate, gates = fixture()
        candidate["metrics"]["p95"]["value"] = 100
        candidate["metrics"]["rps"]["value"] = 8
        self.assertFalse(compare(base, candidate, gates)["passed"])

    def test_error_increase_blocks_faster_latency(self):
        base, candidate, gates = fixture()
        candidate["error_count"] = 9
        self.assertFalse(compare(base, candidate, gates)["checks"]["error_rate_increase"])

    def test_low_samples_fail(self):
        base, candidate, gates = fixture()
        candidate["sample_count"] = 200
        candidate["error_count"] = 0
        self.assertFalse(compare(base, candidate, gates)["checks"]["minimum_samples"])

    def test_different_workload_invalid(self):
        base, candidate, gates = fixture()
        candidate["workload"]["dataset"] = "other"
        with self.assertRaises(ValueError):
            compare(base, candidate, gates)

    def test_missing_metric_invalid(self):
        base, candidate, gates = fixture()
        del candidate["metrics"]["p95"]
        with self.assertRaises(ValueError):
            compare(base, candidate, gates)

    def test_wrong_unit_invalid(self):
        base, candidate, gates = fixture()
        candidate["metrics"]["p95"]["unit"] = "seconds"
        with self.assertRaises(ValueError):
            compare(base, candidate, gates)

    def test_zero_baseline_worsening_fails(self):
        base, candidate, gates = fixture()
        base["metrics"]["p95"]["value"] = 0
        candidate["metrics"]["p95"]["value"] = 1
        result = compare(base, candidate, gates)["metrics"]["p95"]
        self.assertIsNone(result["regression_pct"])
        self.assertFalse(result["passed"])

    def test_bad_numeric_values_invalid(self):
        for value in (float("nan"), float("inf"), -1, True, "10"):
            with self.subTest(value=value):
                base, candidate, gates = fixture()
                candidate["metrics"]["p95"]["value"] = value
                with self.assertRaises(ValueError):
                    compare(base, candidate, gates)

    def test_inclusive_error_gate_with_rounding(self):
        base, candidate, gates = fixture()
        base["error_count"] = 6
        candidate["error_count"] = 8
        self.assertTrue(compare(base, candidate, gates)["checks"]["error_rate_increase"])

    def test_cli_exit_codes(self):
        base, candidate, gates = fixture()
        with tempfile.TemporaryDirectory() as directory:
            paths = [Path(directory) / f"{name}.json" for name in ("baseline", "candidate", "gates")]
            for path, data in zip(paths, (base, candidate, gates)):
                path.write_text(json.dumps(data), encoding="utf-8")
            args = [str(path) for path in paths]
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main(args), 0)
                candidate["metrics"]["p95"]["value"] = 300
                paths[1].write_text(json.dumps(candidate), encoding="utf-8")
                self.assertEqual(main(args), 1)
                paths[1].write_text("invalid JSON", encoding="utf-8")
                self.assertEqual(main(args), 2)
                paths[1].write_text('{"sample_count":1,"sample_count":1000}', encoding="utf-8")
                self.assertEqual(main(args), 2)
                paths[1].write_text('{"sample_count":NaN}', encoding="utf-8")
                self.assertEqual(main(args), 2)

    def test_error_count_cannot_exceed_attempts(self):
        base, candidate, gates = fixture()
        candidate["error_count"] = 1001
        with self.assertRaises(ValueError):
            compare(base, candidate, gates)


if __name__ == "__main__":
    unittest.main()
