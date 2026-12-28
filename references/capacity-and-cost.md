# Capacity planning, resource budgets and cost

Use for capacity claims, infrastructure tradeoffs, cloud/provider costs and performance economics. Do not equate registered users, MAUs or total database rows with simultaneous traffic. Establish workload and safety SLOs before selecting a deployment tier.

## Workload model

Build one row per critical journey/work class: actor, rate (normal/peak requests or jobs per second), concurrency/arrival model, read/write mix, payload/data cardinality distribution, per-journey downstream fan-out, time window, tenancy/geographic skew, success/latency/freshness objectives. Label inputs as measured, agreed target, estimate or unknown. If only daily/monthly volume exists, request or model peak conversion explicitly; do not silently assume uniform traffic.

Estimate demand consistently:

- Dependency demand = sum(journey arrival rate × observed calls per journey), split by dependency and operation class. Include cache miss rates, retries and background activity.
- Mean in-flight requests ≈ arrival rate × mean duration at steady state within identical measurement boundaries (Little's Law). Not a substitute for tail latency or burst peak.
- Replica count for a homogeneous stateless tier: ceil(target peak rate / measured safe per-replica rate); check actual multi-replica behavior. With one replica unavailable, remaining capacity must meet the agreed failure target. Include rolling deploy overlap, autoscaling lag, redundancy and min/max quotas.
- Database connections: sum(max replicas incl. rollout × pools per process × pool max + workers + maintenance reserve); compare provider/DB limits and observed pool utilization. Do not assume all requests require a connection at once; validate wait and saturation.
- Queue steady state: service rate > arrival rate required for stability; if stable and rate constant, estimated backlog drain time = backlog / (service rate - arrival rate). Bursts, retries, job classes, quota caps and service-time variance violate simple assumptions; validate age and recovery.
- Storage/transfer: estimate growth from observed bytes per operation × volume, retention, indexes, replication, backups, compression and egress. Measure real overhead; do not silently drop retention or audit records.

## Capacity measurement

Run authorized isolated workload levels across normal, peak, expected growth and beyond target with safety ceilings. Determine a sustainable point using SLO/error targets, actual successful throughput, queue age trend, resource and cost bounds; record saturation knee and headroom. Repeat warm/cold and failure/recovery as relevant. Check workload distribution and arrival model; scaling may be limited by DB, external quota, lock, hot partition, network or slow startup. Report estimates separately from demonstrated capacity; never claim a specific number of users without a defensible mapping and representative tests.

## Cost model

Use known billing or documented pricing supplied/verified with user approval if real rates matter; otherwise use symbolic formulas or labeled assumptions. Separate fixed and variable monthly components. Estimate compute/worker/GPU time, DB tier/IO/storage, queue/cache, CDN/egress, AI/API calls/tokens, monitoring, backups, idle and redundancy. State currency, billing unit, period and whether discounts/tax are included.

Cost per successful operation = allocated workload cost / completed operations meeting correctness/quality and success criteria. For shared systems document cost allocation method, not just marginal cost; for AI include retries, failed attempts and evaluation-quality gate. Compare identical load, success, latency and quality, not cost divided by attempted requests. Track cost curves at multiple volumes and quota/tier discontinuities.

Choose the lowest operational complexity meeting targets and budget, not the cheapest single line item. Compare no-change/optimize existing path, vertical scaling, horizontal scaling, and architecture changes on measured capacity, risk, cost, time to deliver, ongoing operations, failure modes and reversibility. Avoid recurring spend or infrastructure provisioning without authorization. State when cost/traffic inputs are unavailable and provide the measurements needed to decide.

## Decision record

| Alternative | Measured/provisional capacity | Failure headroom | SLO/error/quality | Cost per success | Risks and migration | Decision |
| --- | --- | --- | --- | --- | --- | --- |
| Existing/optimized path | | | | | | |
| Vertical scale | | | | | | |
| Horizontal scale | | | | | | |
| Additional architecture | | | | | | |

Include the workload model, assumptions, benchmark IDs, growth sensitivity, limiting dependency, rollout/rollback and monitoring. If limits are untested, label result provisional, list the next safe experiment and stop before deployment or capacity commitments.
