# Measurement, observability and regression

## Establish an honest baseline

- Choose the business journey or operation, boundaries (client interaction, HTTP round trip, server handler, query), environment/build, dataset size and distribution, concurrency, arrival rate, request mix, cache state, geographic/network conditions and dependency behavior.
- Separate cold start, warm steady-state, peak, failure and recovery. Use production-like synthetic data and realistic cardinality, time ranges, tenant skew and payloads. Do not load test production/shared services without authorization; set request/worker/time ceilings and abort thresholds.
- Record timestamp, version, duration, completed/failed requests, achieved throughput, concurrency, warm-up exclusion, resource quotas, tool versions and exact reproduction commands. Repeat runs; account for run-to-run variance and environment drift. Keep throughput comparable when comparing latency.
- Distinguish measurement from instrumentation: static evidence of N+1 is a finding, not a measured speedup. Report unavailable signals, sample sizes and confidence.

## 28 — Monitor P95/P99 and distributions

**Detect:** average-only dashboards, slow critical journeys hidden by aggregate latency, endpoint/tenant mix changes, low-volume percentile noise, queuing before request timing, coordinated omission in closed-loop tests.

**Act:** instrument end-to-end and server-side duration with histogram buckets appropriate to the SLO; break down by low-cardinality route, outcome, region and operation; track P50/P95/P99, throughput, error rate, timeouts and saturation. Label measurement boundary and window. Pool raw samples or merge compatible histograms; never average percentiles. Use an arrival-rate/open-loop model when relevant and report dropped or delayed arrivals. Count failed/timed-out requests separately; do not declare fast latency by excluding failures.

**Verify:** compare distributions on the same traffic mix and load; include counts, window, achieved rate and error denominator. P99 estimated from tiny samples is unstable; report uncertainty, not fake precision. Report client experience separately from server metrics.

## 29 — Distributed tracing, structured logging and profiling

**Detect:** unexplained latency, missing dependency spans, slow DB calls, CPU/GC spikes, memory growth, thread starvation, pool saturation, retries or queue backlog.

**Act:** correlate requests and jobs with trace context and structured logs; trace network, DB, cache and worker boundaries. Use sampling appropriate to tail diagnosis and cost; use CPU, allocations, heap, async/thread, I/O and lock profiling as supported. Prefer existing tracing/metrics stack (e.g., OpenTelemetry-compatible instrumentation); avoid introducing another platform unnecessarily. Record queue age, wait vs service time and dependency durations. Control metric cardinality; never log auth tokens, raw personal data or sensitive payloads.

**Verify:** reproduce a slow trace showing the critical path and correlate with resource metrics; test trace propagation across asynchronous boundaries, overhead and redaction. Do not confuse correlation with causation: isolate one factor or perform a controlled experiment.

## 30 — Load, stress and endurance testing

- **Load:** exercise representative steady and peak expected arrival rates; ramp safely. Assert latency percentiles, throughput, error rate, resources and business invariants.
- **Stress:** step beyond planned capacity only in an authorized isolated environment; identify saturation knee, overload behavior, throttling, downstream pressure and recovery. Stop at agreed safety thresholds, avoid real payment/email side effects.
- **Endurance (soak):** sustain a realistic workload long enough to detect leaks, pool/connection exhaustion, queue growth, disk/log accumulation, GC, cache churn and resource drift.
- **Spike/recovery:** test bursts, cold caches, autoscaling lag, dependency failures and restart/recovery when relevant. Verify bounded queues, deadlines, retries and graceful degradation.
- For high-impact or capacity claims, use the benchmark-campaigns.md procedure to predefine independent paired runs, offered/drop accounting and release gates. Choose a tool the repository already uses or supports (e.g., k6, JMeter, Locust, browser automation, BenchmarkDotNet for isolated .NET code). Separate load generator resources, seed representative data, isolate from real users, and document limits. Compare like-for-like runs rather than claiming a single benchmark is universal.

**Verify:** check achieved load vs requested load, sample sizes, ramp/warmup, errors including uncompleted arrivals, stability over time, resource/cost limits and correctness. Preserve reproducible scripts and results without secrets.

## 31 — Performance budgets, SLOs and regression gates

Define measurable targets with stakeholders: critical journey, metric and boundary, percentile or success ratio, observation window, population, budget, and environment. A service-level indicator (SLI) is the measured quantity; an SLO is its goal over a specified window. Do not confuse a benchmark threshold with a production SLO or contractual SLA.

Examples of candidate metrics (targets must be agreed or explicitly provisional):
- Client: LCP, INP, CLS, render/interaction latency, bytes and request counts, mobile jank, startup and memory.
- API: P95/P99, successful throughput, errors/timeouts, CPU, allocation/GC, pool wait and request size.
- Storage: query count/latency, plan estimates vs actual rows, locks, I/O, cache efficiency, replication lag.
- Jobs: queue age, backlog, completion latency, failed/retried attempts.
- Capacity: concurrency, utilization, saturation, cost per successful operation.

Automate inexpensive deterministic checks (query counts, bundle size, contract and pagination tests) in normal CI; run comparable integration/performance tests on an isolated representative environment. Calibrate thresholds using baseline variance; avoid flaky absolute wall-clock limits in noisy CI. Never hide failed measurements. Alert on actionable SLO impact and sustained saturation; define rollback on regression, errors, correctness or cost, not on one noisy sample.

## Interpretation

Report baseline/candidate, absolute and percentage change, units, workload, errors, resource costs, sample count, test version and confidence. A lower P95 with reduced throughput or higher errors is not success. Prefer controlled rollout and monitoring after staging passes; require authorization for production actions.
