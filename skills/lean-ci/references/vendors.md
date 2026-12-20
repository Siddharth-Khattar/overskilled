# Vendors

The principles are vendor-neutral. This file helps translate them and gather measurements. Names and behaviours drift: confirm each in the vendor's current documentation before writing it into a pipeline, and treat this table as a list of what to look up.

## Vocabulary

| Concept | GitHub Actions | GitLab CI | Elsewhere, look for |
|---|---|---|---|
| Job dependency graph | `needs` | `needs` (not only `stages`) | `depends_on`, workflows with requires |
| Reusable check definition | reusable workflow, composite action | `include`, `extends`, components | templates, orbs, shared pipelines |
| Scope decided inside the pipeline | a first job or step that computes outputs | a job that computes variables or a child pipeline; `rules:changes` has pitfalls on branch pipelines | dynamic pipelines, `if_changed` |
| One required verdict | a final always-run job set as the required status | pipeline must succeed, with a final job that judges the others | required status or gate step |
| Cancel superseded checks | `concurrency` with cancel in progress | `interruptible` with auto-cancel of redundant pipelines | "cancel intermediate builds" |
| Never interrupt a deploy | a concurrency group without cancellation | `resource_group`, non-interruptible jobs | concurrency gates, locks |
| Dependency cache | cache action with explicit key | `cache` with `key:files`, cache policy pull or push | cache restore and save steps |
| Who may write caches | save only on the default branch | protected branches and cache policy | branch-scoped cache writes |
| Artifacts between jobs | upload and download artifact, retention days | `artifacts` with `expire_in` | workspaces, artifacts |
| Environments and approvals | environments with protection rules | environments, protected environments, manual jobs | deployment gates |
| Cheaper or bigger runners | runner labels | tags and runner sizes | resource classes |
| Short-lived cloud credentials | OIDC token | ID tokens | workload identity |
| Merge queue | merge queue (plan dependent) | merge trains | bors-style queues |

## Which traps travel

Most traps in `traps.md` are general: fail-open skip conditions, forged or stale proofs, keys that are not a function of their inputs, deploys cancelled mid-flight, optimistic measurement. The ones marked with a vendor name describe that vendor's observed behaviour; on another vendor, treat each as a question to check ("what happens to a required status when its job is skipped here?") and not as a fact.

## Measuring

Collect the same figures on every vendor, keep the raw data, and use the same method before and after.

- **GitHub Actions:** `scripts/gha_run_stats.py`. Use `--since` with the date of a pipeline redesign so old and new job names are not mixed, and `--until` for the before window.
- **GitLab CI:** the `glab` CLI or the REST API. Pipelines per project give status and duration; jobs per pipeline give per-job `duration` and `queued_duration`, the runner and the stage. Compute and storage usage are on the project or group usage quota page.
- **Others:** most vendors expose builds and steps with timestamps through an API or an insights page. Export the last hundred or so runs and compute: wall time per pipeline, time per job and step, queue time, outcomes, re-runs per change.

Billing: read how the vendor charges (unit, rounding, multipliers per runner class or operating system, included allowance, storage) from its pricing page on the day, and recompute cost per job from that. Do not carry rates over from another project or from memory.

## Estimating without history

When runs cannot be read, estimate from the definitions and say so on every figure:

1. List each job's steps and mark the ones that repeat work another job also does (installs, builds, image pulls).
2. Time what can be timed locally: the project's own lint, test and build commands, on the understanding that shared runners are usually slower than a developer machine, often by a factor of two to four for CPU-bound work.
3. Use anything the project itself reports (a README complaint, a badge, an old log).
4. Express findings as counts and shares where seconds are unknown: "three image builds per pipeline where one is needed" is solid without a stopwatch.
5. Make "measure the first ten runs" the first item of the plan's last stage.
