#!/usr/bin/env python3
"""Tests for paired open-loop benchmark campaign evaluator."""
import contextlib
import copy
import io
import json
import tempfile
import unittest
from pathlib import Path

from compare_campaign import compare_campaign, main
from test_compare_metrics import fixture


def campaign_fixture():
    base, candidate, run_gates = fixture()
    for label, run in (("base", base), ("new", candidate)):
        run["workload"]["arrival_model"] = "open-loop"
        run["build_id"] = label
        run["offered_count"] = 1000
        run["dropped_count"] = 0
    candidate["metrics"]["p95"]["value"] = 170
    pairs = []
    for index in range(3):
        b, c = copy.deepcopy(base), copy.deepcopy(candidate)
        b["run_id"], c["run_id"] = f"b{index}", f"c{index}"
        pairs.append({
            "pair_id": str(index), "order": "baseline-first" if index % 2 == 0 else "candidate-first",
            "baseline": b, "candidate": c,
        })
    gates = {
        "min_pairs": 3, "max_offered_rate_deviation_pct": 1,
        "max_drop_rate_pct": 1, "max_drop_rate_increase_pp": 0.5,
        "max_overall_unsuccessful_pct": 2, "min_successful_rate_per_second": 9.8,
        "max_successful_rate_regression_pct": 2, "run_gates": run_gates,
    }
    return {"pairs": pairs}, gates


class CampaignTests(unittest.TestCase):
    def test_good_campaign_passes(self):
        campaign, gates = campaign_fixture()
        result = compare_campaign(campaign, gates)
        self.assertTrue(result["passed"])
        self.assertEqual(result["passed_pairs"], 3)
        self.assertAlmostEqual(result["minimum_candidate_successful_rate_per_second"], 9.95)

    def test_one_bad_pair_cannot_be_hidden(self):
        campaign, gates = campaign_fixture()
        campaign["pairs"][1]["candidate"]["metrics"]["p95"]["value"] = 500
        result = compare_campaign(campaign, gates)
        self.assertFalse(result["passed"])
        self.assertEqual(result["passed_pairs"], 2)

    def test_dropped_traffic_blocks_faster_candidate(self):
        campaign, gates = campaign_fixture()
        run = campaign["pairs"][0]["candidate"]
        run.update(sample_count=800, dropped_count=200, error_count=0)
        with self.subTest("latency could still pass"):
            result = compare_campaign(campaign, gates)
            pair = result["pairs"][0]
            self.assertTrue(pair["checks"]["run_metric_gates"])
            self.assertFalse(pair["checks"]["candidate_drop_rate"])
            self.assertFalse(pair["checks"]["minimum_successful_rate"])
            self.assertFalse(result["passed"])

    def test_under_offered_rate_fails_even_without_drops(self):
        campaign, gates = campaign_fixture()
        run = campaign["pairs"][0]["candidate"]
        run.update(offered_count=950, sample_count=950, error_count=0)
        result = compare_campaign(campaign, gates)
        self.assertFalse(result["pairs"][0]["checks"]["offered_rate_comparable"])

    def test_combined_drops_and_errors_cannot_hide(self):
        campaign, gates = campaign_fixture()
        run = campaign["pairs"][0]["candidate"]
        run.update(sample_count=990, dropped_count=10, error_count=10)
        gates["max_overall_unsuccessful_pct"] = 1.5
        result = compare_campaign(campaign, gates)
        self.assertFalse(result["pairs"][0]["checks"]["overall_unsuccessful"])

    def test_insufficient_pairs_fail(self):
        campaign, gates = campaign_fixture()
        campaign["pairs"].pop()
        result = compare_campaign(campaign, gates)
        self.assertFalse(result["sufficient_pairs"])
        self.assertFalse(result["passed"])

    def test_all_dropped_candidate_is_valid_failed_evidence(self):
        campaign, gates = campaign_fixture()
        run = campaign["pairs"][0]["candidate"]
        run.update(sample_count=0, dropped_count=1000, error_count=0, metrics={})
        result = compare_campaign(campaign, gates)
        pair = result["pairs"][0]
        self.assertFalse(result["passed"])
        self.assertFalse(pair["metrics"]["passed"])
        self.assertTrue(pair["metrics"]["unverified"])
        self.assertEqual(pair["candidate"]["overall_unsuccessful_pct"], 100)
        self.assertIsNone(pair["candidate"]["started_error_rate_pct"])
        self.assertEqual(pair["candidate"]["successful_rate_per_second"], 0)
        with tempfile.TemporaryDirectory() as directory:
            paths = [Path(directory) / "campaign.json", Path(directory) / "gates.json"]
            paths[0].write_text(json.dumps(campaign))
            paths[1].write_text(json.dumps(gates))
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(main([str(path) for path in paths]), 1)

    def test_zero_started_baseline_is_retained_but_cannot_certify_improvement(self):
        campaign, gates = campaign_fixture()
        run = campaign["pairs"][0]["baseline"]
        run.update(sample_count=0, dropped_count=1000, error_count=0, metrics={})
        result = compare_campaign(campaign, gates)
        self.assertFalse(result["passed"])
        self.assertTrue(result["pairs"][0]["metrics"]["unverified"])
        self.assertIsNone(result["pairs"][0]["successful_rate_regression_pct"])

    def test_invalid_metrics_gate_cannot_hide_behind_all_dropped_run(self):
        campaign, gates = campaign_fixture()
        for pair in campaign["pairs"]:
            pair["candidate"].update(sample_count=0, dropped_count=1000, error_count=0, metrics={})
        gates["run_gates"]["metrics"]["p95"]["direction"] = "toward"
        with self.assertRaises(ValueError):
            compare_campaign(campaign, gates)

    def test_inconsistent_accounting_invalid(self):
        campaign, gates = campaign_fixture()
        campaign["pairs"][0]["candidate"]["dropped_count"] = 10
        with self.assertRaises(ValueError):
            compare_campaign(campaign, gates)

    def test_duplicate_pair_and_run_ids_invalid(self):
        for field in ("pair_id", "run_id"):
            with self.subTest(field=field):
                campaign, gates = campaign_fixture()
                if field == "pair_id":
                    campaign["pairs"][1]["pair_id"] = campaign["pairs"][0]["pair_id"]
                else:
                    campaign["pairs"][1]["candidate"]["run_id"] = campaign["pairs"][0]["baseline"]["run_id"]
                with self.assertRaises(ValueError):
                    compare_campaign(campaign, gates)

    def test_mixed_candidate_build_invalid(self):
        campaign, gates = campaign_fixture()
        campaign["pairs"][1]["candidate"]["build_id"] = "another"
        with self.assertRaises(ValueError):
            compare_campaign(campaign, gates)

    def test_same_build_invalid(self):
        campaign, gates = campaign_fixture()
        campaign["pairs"][0]["candidate"]["build_id"] = "base"
        with self.assertRaises(ValueError):
            compare_campaign(campaign, gates)

    def test_workload_drift_invalid_even_within_a_pair(self):
        campaign, gates = campaign_fixture()
        for side in ("baseline", "candidate"):
            campaign["pairs"][2][side]["workload"]["dataset"] = "new"
        with self.assertRaises(ValueError):
            compare_campaign(campaign, gates)

    def test_closed_loop_invalid(self):
        campaign, gates = campaign_fixture()
        campaign["pairs"][0]["candidate"]["workload"]["arrival_model"] = "closed-loop"
        with self.assertRaises(ValueError):
            compare_campaign(campaign, gates)

    def test_drop_rate_increase_gate(self):
        campaign, gates = campaign_fixture()
        gates["max_drop_rate_increase_pp"] = 0.1
        run = campaign["pairs"][0]["candidate"]
        run.update(sample_count=995, dropped_count=5, error_count=0)
        result = compare_campaign(campaign, gates)
        self.assertFalse(result["pairs"][0]["checks"]["drop_rate_increase"])

    def test_successful_rate_regression_gate(self):
        campaign, gates = campaign_fixture()
        gates["max_successful_rate_regression_pct"] = 0
        run = campaign["pairs"][0]["candidate"]
        run.update(sample_count=998, dropped_count=2, error_count=5)
        result = compare_campaign(campaign, gates)
        self.assertFalse(result["pairs"][0]["checks"]["successful_rate_regression"])

    def test_cli_exit_codes_and_strict_json(self):
        campaign, gates = campaign_fixture()
        with tempfile.TemporaryDirectory() as directory:
            paths = [Path(directory) / name for name in ("campaign.json", "gates.json")]
            paths[0].write_text(json.dumps(campaign))
            paths[1].write_text(json.dumps(gates))
            args = [str(path) for path in paths]
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(main(args), 0)
                campaign["pairs"].pop()
                paths[0].write_text(json.dumps(campaign))
                self.assertEqual(main(args), 1)
                paths[0].write_text('{"pairs": [], "pairs": []}')
                self.assertEqual(main(args), 2)
                paths[0].write_text('{"pairs": NaN}')
                self.assertEqual(main(args), 2)


if __name__ == "__main__":
    unittest.main()
