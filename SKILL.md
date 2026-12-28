---
name: performance-and-scalability
description: Audit, diagnose, measure, and improve application performance, scalability, reliability under load, and resource efficiency across frontend, mobile, backend, APIs, databases, caches, networking, infrastructure, and observability. Use for slow pages or endpoints, N+1 queries, excessive API calls, high P95/P99 latency, throughput limits, memory or CPU bottlenecks, concurrency issues, load testing, performance regressions, capacity planning, or production-readiness reviews. Supports evidence-driven optimization and verification without changing business behavior.
---

# Performance and Scalability

Optimize the actual bottleneck, not the technology stack. Preserve functional behavior, authorization, tenant isolation, data consistency, accessibility, maintainability, and operational simplicity. Treat all performance claims as hypotheses until measured.

## Choose an execution mode

- **Audit:** inspect the existing system, identify evidence-backed findings and unknowns, and return a prioritized plan. Do not modify code or infrastructure unless asked.
- **Diagnose:** isolate a reported symptom using existing metrics, traces, profiles, reproducible tests, and source inspection; distinguish root cause from correlation.
- **Implement:** establish a baseline, select the smallest high-impact change, add regression coverage, measure again, and document the tradeoff.
- **Design/scale:** quantify workload, constraints, failure modes, and cost; propose the simplest feasible architecture with explicit capacity assumptions and validation gates.

Respect requested scope, repository conventions, existing architecture, and branch/commit policy. Do not add dependencies, infrastructure, microservices, or paid services merely because they are fashionable. Do not run load tests against production or shared systems without explicit authorization. Use synthetic or sanitized data; redact secrets, PII, and tenant identifiers from reports.

## Workflow

1. **Understand context:** inspect relevant code, deployment topology, runtime, schema and migrations, request lifecycle, existing tests, observability, and business invariants. Identify critical journeys, expected traffic, read/write mix, payload distributions, peak concurrency, dependency limits, and resource/cost constraints. Record unknowns instead of inventing them.
2. **Define success:** choose user-visible and system metrics, measurement boundaries, success/error denominators, service-level indicators, SLOs, and explicit budgets. Establish representative baseline workloads for normal and peak conditions. Use the measurement playbook below; never substitute a microbenchmark for an end-to-end outcome.
3. **Find bottlenecks:** follow the critical path from client to network, server, storage, and external services. Examine traces, query counts, execution plans, profiles, queue age, contention, saturation and tail latency. Record location, evidence, impact, confidence, and affected users. Distinguish a confirmed problem, suspected risk, and missing instrumentation.
4. **Prioritize:** weigh user impact, severity, frequency, cost, effort, risk, dependencies, and confidence. Prefer low-risk elimination of unnecessary work, batching, bounded concurrency and efficient access patterns before caching or scaling. Pick a small change and explain rejected alternatives when material.
5. **Implement safely:** use applicable playbooks and respect their guardrails. Preserve contracts, failure semantics, freshness, transactional boundaries, pagination order, auth, auditing, accessibility, and idempotency. Add tests for normal, edge, concurrent, error and cross-tenant paths as applicable. Prefer backwards-compatible migrations and reversible configuration.
6. **Verify:** reproduce the same workload and environment; compare baseline and candidate metrics, request/query counts, resource use, errors, correctness, and costs. Use comparable samples and report test limitations. Mark unmeasured improvement as unverified; do not assert readiness based on a passing build or a single faster run.
7. **Operationalize:** recommend monitoring, rollout, rollback criteria, ownership and future regression gates. If rollout is authorized, use staged traffic and observe SLOs before expansion. Never silently deploy, change production capacity or weaken safety checks.

## Select playbooks

For a full audit read the measurement guide, all four domain playbooks, and the reporting reference. For targeted investigations, read the measurement guide and only the relevant domain(s); follow the critical path across boundaries as evidence requires.

| Playbook | Coverage |
| --- | --- |
| [Measurement and regression](references/measurement.md) | Baselines, percentiles, tracing, load/stress/soak, SLOs, reproducibility, performance budgets (28–31) |
| [Frontend and mobile](references/frontend.md) | Perceived performance, request deduplication, lazy loading, media, virtualization, rendering, client caching, input control (01–08) |
| [Backend and APIs](references/backend.md) | API efficiency, async I/O, background work, rate limits, payloads, pagination, pooling, resilience (09–16) |
| [Databases and caching](references/database.md) | N+1, indexes, batch operations, projections, plans, transactions, distributed caching (17–23) |
| [Infrastructure and capacity](references/infrastructure.md) | CDNs, horizontal scaling, load balancing, statelessness, capacity and cost (24–27) |
| [Reporting and acceptance](references/reporting.md) | Coverage ledger, severity, findings, decision records, tests, rollout gates and final report |

Read [metric comparison usage](references/metric-comparison.md) when comparing machine-readable baseline and candidate results with the included offline script. Use native testing/profiling tools appropriate to the project; the script evaluates supplied evidence, not application performance itself.

## Completion criteria

- Record applicable checklist IDs 01–31 with status and evidence in full audits; mark non-applicable items with reasons, not assumed passes. For focused requests, cover the relevant IDs only and name the unreviewed areas.
- For each finding distinguish observed defect, plausible risk, and missing evidence; cite exact source locations, observed metrics or reproduction commands.
- For each implemented change give baseline/candidate metrics with units, workload and sample counts, delta, correctness tests, side effects, and remaining uncertainties. If measurement cannot run, explain why and provide reproduction steps.
- Verify correctness and regression gates before declaring an optimization accepted. Passing latency alone cannot offset increased errors, incorrect results, stale or leaked data, or excessive cost.
- Finish with what was done, what remains, measurable results, and the next highest-value step. Never claim support for a specific user count unless representative workload and capacity tests demonstrate it.
