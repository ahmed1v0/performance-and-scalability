# Reporting and acceptance

Use the following artifacts as lightweight templates; adapt them to the user's scope and existing documentation. Do not create unnecessary files in application repositories if chat/report output is sufficient.

## Audit ledger

For a full audit include every ID exactly once. Status: **confirmed issue**, **verified adequate**, **suspected risk**, **not measured**, or **not applicable**. Source inspection can verify a structural property (e.g., a query is batched), but not runtime improvement. Include evidence and acceptance test per row; explicitly label unreviewed and unavailable evidence.

| IDs | Concept |
| --- | --- |
| 01 | Skeleton loading and stable layout |
| 02 | Identical request deduplication |
| 03 | Lazy loading and code splitting |
| 04 | Image/media optimization |
| 05 | List virtualization |
| 06 | Render efficiency |
| 07 | Client caching |
| 08 | Debouncing and event control |
| 09 | Unnecessary API/dependency calls |
| 10 | Async I/O and bounded concurrency |
| 11 | Durable background jobs |
| 12 | Rate limits and overload control |
| 13 | API payload efficiency |
| 14 | Pagination |
| 15 | Connection pooling |
| 16 | Deadlines, retry, circuit breaker |
| 17 | N+1 query elimination |
| 18 | Index optimization |
| 19 | Batch and bulk operations |
| 20 | Column projections |
| 21 | Execution plan analysis |
| 22 | Transactions and locking |
| 23 | Distributed caching |
| 24 | CDN and edge caching |
| 25 | Horizontal scaling and capacity |
| 26 | Load balancing |
| 27 | Stateless application instances |
| 28 | P95/P99 latency distributions |
| 29 | Structured logs, traces and profiles |
| 30 | Load/stress/soak testing |
| 31 | Budgets, SLOs and regression gates |

For broad platform audits, screen conditional extension scope A01–A12 in advanced-workloads.md. Record each as applicable, not applicable (with rationale), or unknown (with evidence needed); assess applicable extensions using the same finding statuses. This complements rather than duplicates the 31-control ledger.

Finding record:
- ID and concise symptom; status, severity, confidence.
- Affected journey and users; exact code/config location or metric/query/trace reference.
- Reproduction steps, workload, observed baseline, expected target; distinguish estimates.
- Root cause or hypothesis, alternative explanations, estimated impact and uncertainty.
- Recommended fix, rejected alternatives if material, effort, dependencies, risk, owner if known.
- Acceptance tests, before/after measurement, rollout and rollback checks.

## Prioritization

Prioritize verified correctness/security blockers and outages before performance refinements. Use high severity for evidenced SLO breach, load collapse, serious user impact or material resource waste; medium for repeated measurable cost/latency that affects an important journey; low for minor improvements or future risk. Missing evidence is a measurement task, not a confirmed defect. Rank by user impact, frequency, confidence, implementation effort and operational risk. Do not invent numerical scores if inputs are unknown.

## Implementation and verification record

| Metric | Baseline | Candidate | Change | Budget | Status |
| --- | --- | --- | --- | --- | --- |
| [metric + unit] | [measured] | [measured] | [absolute/%] | [agreed] | [pass/fail/unverified] |

Include environment/build, workload ID and parameters, duration, runs, sample counts, offered/started/successful rate and dropped/failed work for open-loop testing, errors and resource/cost impact. For repeated campaigns preserve every pair outcome, report latency ranges and worst observed values without averaging percentiles, and distinguish metric gate pass from release readiness. Report correctness and security regression suite results separately. For missing measurements state blockers and exact reproducible commands; never treat missing data as zero or a pass.

Regression checks to select based on change:
- Functional contracts and expected results; authorization, tenant boundaries, data freshness, audit, accessibility.
- Concurrency, cancellation, ordering, idempotency, error/fallback behavior, migration/rollback, restart and recovery.
- Performance: controlled same-workload baseline vs candidate, independent repeats for high-impact work, budgets, offered/achieved/successful rates and drops, error rate, resource saturation, representative datasets. Gate AI quality and cost per quality-passing task if relevant.
- Release: staged rollout only if authorized; rollback triggers and mechanism, alerting, owner and post-rollout observation.

## Handoff

End every task with completed work, measured results, evidence gaps, tradeoffs/risks, remaining work in priority order, and next recommended step. Include files/commits and actual test outcomes if changes were requested. Do not present guessed traffic capacity or an untested optimization as production-ready.
