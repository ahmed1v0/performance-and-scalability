# Root-cause diagnosis and profiling

Use when symptoms are ambiguous, performance regresses, or a proposed fix lacks causal evidence. Pair with measurement.md. Diagnose the constrained resource on the critical path before selecting an optimization. A bottleneck can move after a change; remeasure the whole journey.

## Investigation sequence

1. Pin down the slow operation: route/interaction/job, affected cohort, time window, error behavior, environment/build and workload. Compare a healthy and slow instance/window where possible. Separate client time, network wait, queueing, server service time and dependencies; parallel spans overlap, so do not sum them blindly.
2. Establish a bounded reproduction using synthetic/sanitized data. Capture a waterfall or trace and correlate timestamps; examine request rate, error rate, duration distribution and saturation together. Compare normal versus slow requests using the same boundaries, not merely overall averages.
3. Form a falsifiable hypothesis: expected causal signal, counterexample, measurement and intervention. Inspect exact code, query or resource limit; profile only the relevant interval with production-safe overhead. Prefer profiles in isolated representative environments.
4. Make one controlled change in an authorized environment or compare naturally occurring conditions; preserve workload, inputs, cache state and resource quota. Verify the predicted signal and the user-visible result. Keep alternative hypotheses when evidence is inconclusive.
5. Record trace/profile/query artifact references, version, bottleneck, alternatives, confidence, measurement limitations and next experiment. Never treat a profiler's largest aggregate time as necessarily the user's critical path.

## Symptom-to-evidence guide

| Symptom | Check first | Hypotheses / discriminator |
| --- | --- | --- |
| CPU saturated, throughput plateaus | Thread/core CPU, sampled inclusive/self time, run queue, throttling/quota, allocation and GC | Hot loop, serialization, regex, compression, crypto, excessive work; high wall time with low CPU points elsewhere. |
| CPU low, P99 high | Span latency, worker/connection pool wait, queue age, blocked threads, lock waits, external requests, DNS/TLS | I/O wait, sync-over-async, bounded dependency, retries, head-of-line blocking; compare wait vs service time. |
| Increasing memory or OOM | Heap/working set over time, allocation rate, live objects after GC, retention roots, buffers, native memory, container limit | Leak, unbounded cache/queue, oversized response, high allocation churn; separate live heap retention from reusable allocated capacity. |
| Long GC pauses | Allocation rate, generation/heap distribution, pause time and frequency, large object allocations | Excess materialization, buffer churn or large object retention; reduce allocations before tuning collection settings. |
| API slow, DB busy | Generated SQL, query count, waits, actual rows/loops, plan, logical reads, network and pool waits | N+1, poor plan, lock contention, offset, over-fetching, storage limits. |
| API slow, DB idle | Serialization, auth/dependency spans, outbound pool wait, worker/thread exhaustion, per-tenant queue age | External bottleneck, application contention, network or retry amplification. |
| Good P50, poor P99 | Per-route histogram, errors/timeouts, retries, tenant/data skew, GC, cold start, queue age | Rare expensive work or saturation; check sample sizes and distinguish outliers from systematic cohorts. |
| UI feels slow despite fast API | Network waterfall, JS long tasks, render/commit profile, LCP/INP/CLS or native frame timing, bytes and decode | Main-thread work, layout shift, slow asset, repeated render, stale data, hydration; measure on representative devices. |
| Slow first request only | Initialization spans, cold readiness/startup, JIT, connection creation, cache warmup, lazy module loading | Cold-start bottleneck; report separately from steady state, avoid hiding user-visible first hit. |
| Healthy server but timeout/spikes elsewhere | DNS resolution, TCP/TLS setup, round trips, retransmits, proxy/LB timeouts, packet size, region/egress | Transport, idle connection, cross-region latency, client network; correlate client and server boundaries. |
| Stable traffic, growing jobs backlog | Accepted/completed rate, queue age distribution, attempts, DLQ, downstream quotas, worker utilization | Arrival exceeds service, poison jobs, unfair scheduling, retries; measure successful completion and age, not just enqueue latency. |
| Scaling replicas changes little | Per-instance throughput, shared DB/cache/queue limits, locks, partition skew, connection budget, resource cost | Shared bottleneck, coordination, serial fraction, noisy neighbor, scaling lag. |

## Runtime and algorithmic efficiency

- Inspect input-size scaling (e.g., 100, 1k, 10k representative items). Distinguish asymptotic growth, repeated enumeration, nested scans and unnecessary sorts from constant overhead. Choose bounded maps/sets, precomputed indexes, one-pass aggregation or algorithms justified by actual input/space constraints. Preserve equality, ordering, numerical precision and concurrency semantics. Measure scaling curve and memory.
- Profile CPU using sampling first; use tracing/instrumentation only for specific timing or allocation questions. Separate on-CPU versus off-CPU time, self versus cumulative costs. Avoid interpreting a blocked thread as CPU consumption. Record sample rate and overhead.
- Investigate allocation churn, copies and large buffers; use streaming or bounded batches when suitable. Avoid premature pooling (retained memory and stale state); clear sensitive data and dispose resources correctly. Compare allocation rate, retained bytes, GC pauses and peak memory, not one snapshot.
- Investigate lock contention, queue wait and thread starvation; narrow critical sections only where invariants hold, move external I/O outside locks when safe, bound concurrency to downstream capacity. Do not increase thread/worker counts as a default cure.
- Profile network steps and dependency calls, use existing keep-alive/reuse, avoid chatty cross-region traffic and oversized requests. Measure connection creation/reuse and bytes; retain TLS, authentication and timeout correctness.

## Stack-specific investigation examples (adapt, do not require)

- .NET/ASP.NET Core: inspect runtime/ASP.NET metrics, request traces, thread-pool and GC allocation counters; use dotnet-counters or dotnet-trace against authorized processes when installed; inspect async call chains and EF Core generated SQL. Use BenchmarkDotNet for isolated measured code, not API capacity.
- PostgreSQL/SQL Server: inspect wait and query statistics already available and representative plans; actual plan collection can run the statement and be expensive. Use safe read-only inspection and authorized isolated representative execution. Inspect estimates, actual rows/loops, buffers/logical reads, wait and lock behavior.
- React/Next.js/mobile: use production build, browser network/performance and React profiler/native tooling; compare development-only repeated effects versus production behavior, test actual target devices and constrained networks. Inspect bundle/waterfall/main thread before applying memoization.

## Stop conditions

Stop invasive diagnostics if they expose data, create excessive overhead, trigger production impact or need permission. Report safe observed evidence and request authorization for the next narrow experiment. If no runtime is available, produce a ranked static review with unverified hypotheses and reproducible commands, not fabricated performance gains.
