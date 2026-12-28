# Offline metric regression comparison

Use only for already-collected, comparable aggregate measurements. Do not treat the script as a benchmark, statistical significance test or production readiness gate by itself. Use a native load generator/profile tool to collect data; use multiple runs and analyze variance outside this script.

Run from the skill root:

```bash
python3 scripts/compare_metrics.py baseline.json candidate.json gates.json
python3 scripts/compare_metrics.py --help
python3 scripts/test_compare_metrics.py
```

Run files use identical workload metadata (include arrival rate, concurrency, cache state, measurement boundary, dataset, environment and run duration; exclude version/timestamp so candidate can change). The workload object must be nonempty and contain all required keys. Record total request attempts and errors; measure throughput across identical steady-state windows. Metric units must match both runs and the gate; direction is declared by the gate. Metric values must be finite, non-negative numbers, and units must be explicit. Additional metrics may be included.

Example baseline and candidate schema:

```json
{
  "workload": {
    "id": "list-jobs-steady",
    "environment": "isolated-staging",
    "dataset": "seed-v2-100k",
    "duration_seconds": 120,
    "arrival_rate_per_second": 50,
    "concurrency": 20,
    "cache_state": "warm",
    "boundary": "HTTP end-to-end"
  },
  "sample_count": 6000,
  "error_count": 12,
  "metrics": {
    "p95_latency": {"value": 230, "unit": "ms"},
    "p99_latency": {"value": 410, "unit": "ms"},
    "throughput": {"value": 49.9, "unit": "requests/s"}
  }
}
```

Gates require an explicit minimum sample count, maximum error-rate percentage and maximum error-rate increase in percentage points, plus at least one metric rule. Define rules for actual user-approved budgets and meaningful regression tolerance. Include throughput and latency gates for load tests so reducing work cannot mask a regression. Example (illustrative values only):

```json
{
  "min_sample_count": 5000,
  "max_error_rate_pct": 1,
  "max_error_rate_increase_pp": 0.2,
  "metrics": {
    "p95_latency": {"unit": "ms", "direction": "lower", "budget": 250, "max_regression_pct": 5},
    "p99_latency": {"unit": "ms", "direction": "lower", "budget": 450, "max_regression_pct": 10},
    "throughput": {"unit": "requests/s", "direction": "higher", "budget": 48, "max_regression_pct": 5}
  }
}
```

Every metric rule requires an absolute budget, direction and nonnegative regression tolerance. A zero baseline has undefined relative percentage; a worsening from zero fails the relative gate, while equal or improving still must meet the absolute budget. No missing metric, unit or incomparable workload can pass. Both JSON evaluators reject duplicate object keys and nonstandard NaN/Infinity constants. Exit 0 means the supplied gates passed; 1 means a valid comparison failed; 2 means evidence/config was invalid or unreadable. A nonzero result is not proof the candidate is bad: investigate workload consistency, noise, sample size and external dependencies. Never change budgets after seeing results merely to pass. Inspect logs, correctness tests and resource/cost data before acceptance.
