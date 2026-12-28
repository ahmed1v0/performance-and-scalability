# Paired benchmark campaign evaluator

Offline companion to compare_metrics.py. Use for recorded repeated **open-loop** steady-state benchmark results. It does not generate traffic, estimate statistical significance, infer causality, authenticate evidence, or prove production readiness. For workload design and interpretation read benchmark-campaigns.md. For the underlying run metric gates see metric-comparison.md.

Run from the skill root:
```bash
python3 scripts/compare_campaign.py campaign.json gates.json
PYTHONDONTWRITEBYTECODE=1 python3 scripts/test_compare_campaign.py
```

A campaign is a JSON object with a nonempty pairs array. Each pair has unique pair_id, execution order (baseline-first or candidate-first), and baseline/candidate run objects. Each run extends the existing run schema with unique run_id, build_id, offered_count and dropped_count; add arrival_model: open-loop to workload. Use the identical workload object for every run and the same respective baseline/candidate build IDs, with distinct baseline versus candidate IDs. The evaluator rejects repeated run IDs, mixed builds/workloads, inconsistent counts, invalid numeric values and duplicate JSON object keys. It cannot establish independence from identifiers alone: execute distinct runs and preserve raw artifacts.

Illustrative run (all targets/examples are synthetic):
```json
{
  "run_id": "base-1",
  "build_id": "baseline-sha",
  "workload": {
    "id": "candidate-list-v1",
    "environment": "isolated-staging",
    "dataset": "synthetic-100k",
    "arrival_model": "open-loop",
    "duration_seconds": 100,
    "arrival_rate_per_second": 10,
    "concurrency": 20,
    "cache_state": "warm",
    "boundary": "scheduled HTTP attempts"
  },
  "offered_count": 1000,
  "dropped_count": 5,
  "sample_count": 995,
  "error_count": 5,
  "metrics": {
    "p95_latency": {"value": 200, "unit": "ms"},
    "p99_latency": {"value": 350, "unit": "ms"}
  }
}
```
Here sample_count means started attempts, including started incomplete/time-out requests recorded as errors at the agreed cutoff. offered = started + dropped. If all offered attempts are dropped, record sample_count and error_count as zero, dropped_count equal to offered_count, and omit undefined request metrics (an empty metrics object is valid in this case). The pair is retained as a failed gate with undefined started-error rate and latency comparison rather than invalid evidence. A zero-start baseline also cannot certify a relative improvement. A pair wraps a baseline and a candidate run using the above fields. Provide at least the preselected minimum number of independent pairs, not duplicated samples. Example gate document:
```json
{
  "min_pairs": 3,
  "max_offered_rate_deviation_pct": 2,
  "max_drop_rate_pct": 1,
  "max_drop_rate_increase_pp": 0.5,
  "max_overall_unsuccessful_pct": 2,
  "min_successful_rate_per_second": 9.8,
  "max_successful_rate_regression_pct": 2,
  "run_gates": {
    "min_sample_count": 900,
    "max_error_rate_pct": 1,
    "max_error_rate_increase_pp": 0.5,
    "metrics": {
      "p95_latency": {"unit":"ms","direction":"lower","budget":250,"max_regression_pct":5},
      "p99_latency": {"unit":"ms","direction":"lower","budget":400,"max_regression_pct":5}
    }
  }
}
```

All pairs must pass the underlying run gates, scheduled-rate fidelity (baseline and candidate), candidate drop, drop increase, overall unsuccessful work (drops + started errors / offered), minimum successful rate and relative successful rate regression. A baseline may have poor quality/performance as the problem under investigation; report baseline failures/limits and never label them healthy by default. Candidate and baseline both must offer the declared workload within tolerance. Output includes all pair checks, rates and the worst candidate observed outcomes; percentiles are never averaged.

Exit 0: all configured checks passed for the supplied campaign. Exit 1: valid evidence failed one or more checks, including insufficient pairs. Exit 2: malformed or incomparable evidence. Run quality/correctness/security checks separately; this tool compares aggregate metrics, not output quality or production SLOs. It cannot establish that a count was honestly recorded or that runs were independent. Review raw data and workload manifests and analyze variance; do not selectively remove failing runs.
