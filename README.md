# Performance and Scalability

An evidence-first engineering skill for coding agents that audit, diagnose, and improve application performance and scalability.

Find the bottleneck, measure it, make the smallest useful change, and verify that the application is still correct and reliable under load.

## Quickstart

Install the complete skill directory for Codex. From a Bash-compatible terminal:

```bash
mkdir -p "$HOME/.agents/skills"
git clone https://github.com/ahmed1v0/performance-and-scalability.git "$HOME/.agents/skills/performance-and-scalability"
```

For project-specific installation, place the same directory under `.agents/skills/` in the target project instead. Keep [SKILL.md](SKILL.md), `references/`, and `scripts/` together. See the [Codex skill discovery guidance](https://developers.openai.com/blog/eval-skills) for how to invoke skills.

Start a Codex session in your application repository and try:

> Use $performance-and-scalability to audit one slow endpoint. Show the evidence, propose one measurable baseline/candidate comparison, and make no code changes.

Other examples:

- **Diagnose:** Use $performance-and-scalability to investigate high p95 latency on the candidate-list API. Trace the request, inspect query counts and execution plans, and separate confirmed bottlenecks from suspected risks.
- **Implement:** Use $performance-and-scalability to establish a baseline, fix the highest-impact verified bottleneck, add regression coverage, and measure the same workload again.
- **Design:** Use $performance-and-scalability to evaluate capacity and cost for our expected peak traffic. Document assumptions, constraints, failure modes, and validation gates without deploying changes.

## What it covers

The skill includes 31 core controls and 12 optional advanced workload extensions, with guidance for frontend and mobile, backend and APIs, databases and caching, infrastructure, AI workloads, and cost.

| Area | Playbook |
| --- | --- |
| Measurement, latency, throughput, load tests, SLOs | [Measurement and regression](references/measurement.md) |
| Rendering, request deduplication, lazy loading, client caching | [Frontend and mobile](references/frontend.md) |
| Async I/O, queues, rate limits, payloads, pagination | [Backend and APIs](references/backend.md) |
| N+1 queries, indexes, execution plans, transactions, caching | [Databases and caching](references/database.md) |
| CDNs, load balancing, horizontal scaling, resource budgets | [Infrastructure and capacity](references/infrastructure.md) |
| Profiling, contention, queue saturation, root-cause analysis | [Diagnostics](references/diagnostics.md) |
| Runtime, multitenancy, realtime, AI, resilience | [Advanced workloads](references/advanced-workloads.md) |
| Capacity assumptions, cost per successful operation | [Capacity and cost](references/capacity-and-cost.md) |
| Repeated comparisons, dropped traffic, release gates | [Benchmark campaigns](references/benchmark-campaigns.md) |
| Evidence, severity, findings, acceptance and rollout | [Reporting](references/reporting.md) |

## Why faster does not always mean better

A synthetic test in this repository compares the following benchmark runs:

| Metric | Baseline | Candidate |
| --- | ---: | ---: |
| p95 latency | 200 ms | 170 ms |
| Offered requests | 1,000 | 1,000 |
| Dropped requests | 0 | 200 |

The candidate appears 15% faster at p95, but 20% of offered requests never start. The campaign evaluator rejects the result: lower latency cannot hide dropped traffic or reduced successful throughput.

Try the focused test from the skill repository root (Python 3, standard library only):

```bash
cd scripts
python3 -m unittest test_compare_campaign.CampaignTests.test_dropped_traffic_blocks_faster_candidate
```

A passing unit test means the evaluator correctly rejected the synthetic campaign. This example is not a real application benchmark.

## Evaluate your own measurements

The optional Python helpers evaluate supplied evidence; they do not generate traffic or profile an application.

- [Metric comparison](references/metric-comparison.md): compare a baseline and candidate against predefined budgets.
- [Campaign evaluator](references/campaign-evaluator.md): evaluate independent paired open-loop benchmark runs, including offered work, dropped traffic, success rates, and metric gates.

Use the native profiling and load-testing tools that fit your stack. Establish acceptance criteria before testing, preserve business behavior, and keep production load tests explicitly authorized. A passing build or a single faster run does not establish production readiness.

## Expected output

- Prioritized findings with source locations, observed evidence, and confidence.
- Baseline and candidate measurements with units, workload, sample counts, and limitations.
- Correctness, security, and regression checks.
- A concise summary of the changes, tradeoffs, remaining risks, and next step.

Start with [SKILL.md](SKILL.md) for the full workflow.
