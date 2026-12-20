# Scouting

Interview the repository before the person. The goal is a facts sheet complete enough that the interview only has to cover decisions.

## What to read

Read whatever exists; do not assume a layout. Stop reading a category once its rows on the facts sheet are filled.

**The project**
- Languages, package managers and their lockfiles, runtime version pins, monorepo or single package, what gets built and what gets deployed.
- Test runners and how tests reach external services (databases, queues, browsers).
- Agent and contributor instruction files and any engineering or decision docs. They often state constraints (budget, hosting, banned tools, landing rules) that settle interview questions.

**The pipeline**
- Every workflow or pipeline definition and any shared or reusable pieces: triggers, jobs and their dependency graph, runner types, caches (keys, paths, who saves), artifacts and retention, concurrency rules, permissions, where secrets are used, timeouts.
- Local gates: hooks, task runner targets, scripts. Compare their commands with the pipeline's.
- Branch and merge rules as the host reports them: required statuses, up-to-date rule, merge method, who can bypass, environments and their protections.

**Delivery**
- Environments, deploy tool and its config, container build, migrations, health checks, release and rollback procedure, how a production release is triggered and by whom.

**History**
- Recent pipeline runs: duration per job and per step, queue time, outcomes, cancellations, re-runs per change, which steps fail and why. Take enough runs to see variance; split by trigger and by kind of change.
- Billing: plan, allowance, unit and rounding, spending limit, storage in use for caches and artifacts, and which cache entries are still read.
- Version control: commit cadence, how many changes land per day and whether they arrive in bursts, share of documentation-only changes, number of contributors or agents working in parallel.

**Earlier decisions**
- The project's pipeline record, if this skill or a person wrote one. Its answers stand unless the facts changed.

## Measuring

For GitHub Actions, run `scripts/gha_run_stats.py` from this skill's folder. It prints, for the runs in the window: the date range and run identifiers covered, counts by workflow and outcome, job-minutes by job and runner label including cancelled and failed runs, percentiles per job and per step, queue time, check runs per branch, and cache and artifact storage by key family with where entries were written and when they were last read.

- A pipeline that was redesigned has two histories under the same job names. Find the redesign date in version control and always pass `--since` for the current layout and `--until` for the old one. Say how many runs the current layout has; a handful is a hint, not a baseline.
- Pass `--json` and keep the output in a scratch location, so the after-measurement uses the same method and nothing is hidden by row limits.
- The script does not know money, plan usage, merge rules or lead time to production. Read prices and month-to-date usage from the vendor's billing page or API, rules from the host, and lead time from the timestamps of a change's first push and its production deploy.

For other vendors, and for estimating when no history can be read, see `vendors.md`.

## Classifying

| Signal | Points to |
|---|---|
| No pipeline definitions | Greenfield |
| Definitions exist but have never run green | Greenfield; keep what is sound |
| A pipeline in use, changes landing regularly | Brownfield |
| A pipeline clearly in use (docs, badges, complaints, commit history) whose runs you cannot read | Brownfield, working from estimates |
| A pipeline that was recently rewritten | Brownfield; measure the current layout only and say how few runs it has |
| A simple, young pipeline in a repository gaining contributors, packages or environments | In between |

A repository can be greenfield for delivery and brownfield for checks. Classify the two separately when they differ.

## Facts sheet

Fill every row or write `unknown` with the reason. Each figure names its source (run identifiers, file and line, or the API call) and its n. For greenfield, fill Project, Flow, Mode and Already decided, and write `none yet` for the rest. Rows that need host access you do not have are `unknown: no access`; do not spend effort working around that.

```markdown
## Project
- Stack and package managers:
- What is built and deployed, and where:
- Constraints stated in project docs:

## Pipeline today
- Vendor, plan, runner types:
- Check definition(s) and triggers:
- Jobs and their order (graph):
- Required status(es) and merge rules:
- Caches (what, key, who writes):
- Artifacts (what, retention):
- Concurrency and cancellation:
- Secrets and where they are exposed:
- Local gate and how it relates to CI:

## Delivery today
- Environments and how each is deployed:
- Migrations, health checks, rollback:
- How production is released and by whom:

## Measurements (n runs, date range)
- Full check: p50 / p90 wall, billed per run:
- Slowest jobs and steps:
- Deploy: time to live, whole job, billed:
- Lead time, change pushed to production:
- Failed and cancelled share of billed time:
- Re-runs per change:
- Cache store: size, entries, live versus dead:
- Artifact storage:
- Month-to-date usage against allowance:

## Flow
- Changes per day, burstiness, parallel contributors or agents:
- Documentation-only share of changes:

## Mode
- Greenfield / brownfield / in between, with the evidence:

## Already decided (from the pipeline record or docs)
-
```
