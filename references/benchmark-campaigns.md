# Reproducible benchmark campaigns and release gates

Use after the measurement guide for high-impact changes, production readiness, scalability claims or regressions. One passing run, one aggregate percentile, or an isolated benchmark cannot establish end-to-end readiness. An offline evaluator checks supplied numbers; it does not produce measurements or validate the truth of the evidence.

## 1. Plan before running

Document:
- Question/hypothesis and changed variable, baseline and candidate build IDs; reference the relevant audit IDs and correctness constraints.
- Authorized isolated environment, runtime/resource limits, dataset identity and cardinality/distribution, tenancy mix, warm/cold cache policy, dependency stubs/sandbox, region/network, generator location/capacity.
- Workload manifest: journey mix, input sizes, offered arrival/concurrency model, peak rates and durations, ramp/warmup/steady/cooldown boundaries, drop/timeout accounting, sample minimum, number of paired independent repetitions and order strategy.
- Gates agreed before results: latency percentiles/SLOs, offered/achieved/successful rate, errors/timeouts/dropped work, correctness and privacy, CPU/memory/queue age, cost; abort criteria for unsafe resource pressure, unexpected traffic or data visibility. Choose variance-aware regression tolerances; justify them.
- Isolation/cleanup: fake recipients/payment providers, synthetic test data, bounded users/queues/durations and authorization. Do not generate production traffic or run destructive failure tests unless explicitly authorized.

## 2. Design tests for the question

| Test | Goal | Representative evidence |
| --- | --- | --- |
| Microbenchmark | Quantify a specific algorithm/allocation cost | Input size curve, CPU, allocation, warm-up, several repeats |
| Component/integration | Verify query counts/contracts/concurrency | Generated SQL, fixed cardinality, actual query count, isolation, idempotency |
| Journey/E2E | User-visible performance and correctness | Browser/user timing, request waterfall, error/empty states, accessibility |
| Steady/open-loop load | Support target business arrival rate | P95/P99, offered/started/successful rate, dropped, resource use |
| Closed-loop concurrency | Model bounded interactive users | Concurrency, think time, achieved rate, completion, latency; don't compare against open-loop claims |
| Ramp/stress/spike | Find saturation knee and overload recovery | Increasing offered rate, queue age, rejected/failed traffic, recovery |
| Soak | Detect accumulation/leak or degradation | Trend of working set, retained heap, GC, queue age, handles, costs |
| Fault/recovery | Verify isolation and resilience | Dependency timeout, restart, controlled failure, retries, loss/duplicates, recovery |
| Quality/cost (where relevant) | Verify business output quality per spend | Fixed evaluation set and quality gates, task success, tokens/provider costs |

Select native tools already supported in the repository. Run generator separately if possible, validate its bottleneck and scheduled rate; do not mistake generator exhaustion for service capacity. Separate cold-start results and timeouts from steady-state success latency.

## 3. Account for all offered work

In an open-loop steady interval, offered work includes attempts the generator intended but could not start. Count started attempts, not only completions. Started attempts that fail, time out or remain incomplete by the defined cutoff must count as unsuccessful; don't silently drop them. Keep scheduled drops separate from server failures. Record:
- Offered rate = scheduled work / interval; achieved start rate = started / interval.
- Successful throughput = (started - unsuccessful started) / interval; total unsuccessful offered = dropped + unsuccessful started.
- Drop rate = dropped / offered; error rate = unsuccessful started / started. Report both; do not replace one by the other.
- Request latency distribution boundary, including how timeouts are represented. Avoid coordinated omission; use appropriate arrival scheduling and latency tracking. Report P95/P99 and sample sizes separately from failure/drop outcomes.

For closed-loop tests, state concurrency and think time; do not invent scheduled drops. Analyze achieved successful rate and response time at comparable conditions, using compare_metrics.py where appropriate.

## 4. Repeat independently and compare honestly

Use multiple independent baseline and candidate runs (typically at least three pairs for important decisions; choose count ahead of time based on observed noise). Reset controlled state between runs, alternate or randomize order, isolate neighbors and compare the same workload, dataset, quotas, boundary and window. Version artifact manifests and preserve all valid runs, including disappointments; if an invalid run is excluded, explain the reason and rerun the affected pair. Do not average P95/P99 across runs: report per-run values, spread/range and worst observed outcome; aggregate distributions only from compatible raw samples/histograms. Distinguish material regression from noise; if ambiguous, collect fresh data or improve isolation. Keep different workload levels as separate campaigns.

Use the optional offline paired evaluator in [campaign evaluation](campaign-evaluator.md) to check previously recorded, comparable open-loop runs. Every pair must pass the supplied gates; no majority vote or cherry-picked run. It reports worst outcomes across runs, not a statistical significance estimate. Use human review for distributions, quality, correctness, load-generator fidelity, causal inference and production SLOs.

## 5. Continuous integration and safe rollout

- Per change: run deterministic guards (contract tests, bounded query counts, bundle size, pagination/streaming resource limits, correct tenant partitions, idempotency, quality checks). Keep variable wall-clock tests in calibrated dedicated runners. Archive manifests, raw outputs, commit/build identifiers and summaries with no secrets.
- Periodically / for significant changes: run representative paired load campaigns and targeted soak/fault tests in isolated staging; cost/authorization limits apply. Compare only compatible baselines (including workload version), explicitly re-baseline after intentional workload/environment changes with approval.
- Before release: verify data/migration compatibility, feature flag or safe rollback path, resource quotas, observability, assigned owners, thresholds and release decision. A metric gate passing with failing correctness/security/quality is still a failed release.
- If explicitly authorized to deploy: canary/stage cohorts, compare equivalent traffic and windows, check error budget burn, tail latency, successful throughput, saturation, queues and quality/cost. Avoid routing sensitive or production side effects to unapproved experiments. Halt or roll back on agreed thresholds; do not automatically roll back irreversible migrations without a safe plan. Post-release observe enough representative traffic before claiming production verification.

## 6. Deliverable

Report the workload manifest and tested build IDs, all pair outcomes, before/after measured ranges and per-run P95/P99, offered/start/success rates, errors/drops, resource/cost, correctness/quality gates, limitations and action. Mark overall status: passed supplied metric gates, failed gates, or unverified/invalid evidence; distinguish from production readiness decision.
