# Principles

The guiding direction for diagnosis and design. Each principle gives the rule, the reason, what to look for, and the usual move. They are vendor-neutral on purpose: look up the current syntax and limits of the CI system in front of you before writing any of it down.

Where a principle offers a default and an option, start from the default. Take the option only when its preconditions hold in this repository, and say so in the plan.

## Contents

1. Shape
2. Skipping work safely
3. Caching
4. Artifacts and promotion
5. Concurrency and landing
6. Deploy safety
7. Security
8. Cost
9. Reliability
10. Feedback for people and agents
11. Measurement
12. Growing without rewrites

## 1. Shape

**One definition of the checks.** The same check definition runs for a proposed change and for the main line, and one local command runs the same commands. Three copies drift, and then "passes locally, fails in CI" is a design property.
- Look for: check lists duplicated between workflows, hooks and scripts; a local gate that runs a different command than CI.
- Move: one reusable definition called from each trigger; local entry point invokes the same scripts.

**Cheap and decisive first, independent work in parallel.** Order by cost and by how often a check fails. Use a dependency graph, not rigid stages: a job waits only for what it actually needs.
- Look for: a single job running everything in sequence; a slow suite in front of a formatter; setup that could overlap (a database image pulling while packages install).
- Move: split by resource need and independence. Weigh each split against per-job overhead (checkout, toolchain, install: often 20 to 40 seconds) and against how the vendor bills (see Cost).

**Checks report everything; gates fail fast.** Within checking, let independent checks run to the end so one run shows every failure. Between phases, stop as early as possible: nothing deploys after a failed check.
- Look for: a run that reveals one failure per attempt; a matrix that cancels siblings on first failure.

**Shard by measured time, and prove the split is complete.** Shard only when the test job is the critical path and setup is a small part of it; each shard pays setup again. Splitting by file count balances poorly: split by recorded duration, and make it impossible for a file to fall out of every shard without the run failing.
- Look for: shards with very different durations; a custom split with no completeness check.

**One required verdict with a stable name.** Exactly one status decides whether a change may merge. While the pipeline is a single job, that job is the verdict. Once jobs split, a final job takes over the same name: it runs always, reads the result of every job it depends on, expects "skipped" only where a skip was decided on purpose, and fails otherwise. Merge rules then never change when the layout does. Jobs that run only on the main line (publish, deploy) depend on the verdict; they are not part of it.
- Look for: several required statuses, trigger-level path filters on a required workflow, a final job without an always-run condition.
- Why it matters: on some vendors a skipped required check counts as passing and a filtered-out workflow leaves the check pending forever. See traps.

## 2. Skipping work safely

**Never prove the same thing twice.** The fastest check is the one already done. In order of strength:
1. Scope by what changed, decided inside a job that always runs (documentation-only changes skip code checks).
2. Run only what the change can affect (affected projects, test impact), with the full suite still run somewhere authoritative.
3. Reuse a recorded result for identical content: key the result on a fingerprint of the inputs that matter, not on the commit, so a rebase over unrelated changes or a re-push of the same code is free.

**Skipping fails closed.** Every rule that skips work has an explicit "in doubt, run everything" branch: unknown base, empty diff, lookup error, malformed record.
- Look for: skip conditions that are true when an output is missing or empty; "docs" patterns broad enough to match files that a check reads.

**A reused result must be unforgeable and about the same inputs.**
- Default: reuse the verdict only; rebuild or attest the deployable on the trusted branch.
- Option, single trust domain only (every author with write access is trusted, no forks, no outside collaborators): also reuse the build produced by the proving run. Preconditions: the record is accepted only from a successful run of the real check definition, in the same repository, whose own source matches the fingerprint; only the final verdict writes it; build output is a pure function of fingerprinted inputs.
- Look for: results or caches that an untrusted or unmerged change can write and a trusted run will read.

## 3. Caching

**Cache what is expensive to rebuild and exact to key.** Candidates, cheapest to get right first: the package manager's download store, toolchains, container layers, build outputs, installed dependency trees.
- Default: cache the package store and let the installer run.
- Option: cache the installed tree and skip the installer. Preconditions: install scripts cannot run or are denied, and the key covers the lockfile, the manifest, runtime and package manager versions, operating system and architecture.

**The key is a complete function of the inputs.** If two different inputs can produce the same key, some run will get the wrong contents.
- Installed trees and build outputs that are used without re-verification: exact key only, and a clean miss otherwise.
- Package download stores and incremental build caches that revalidate their own contents: a prefix fallback is normal and saves a full rebuild on every lockfile change.

**One writer, many readers.** Save from the trusted main line only; proposed changes restore. This stops per-branch copies of the same cache and closes a poisoning path.

**Nothing accumulates.** Know the vendor's scope, quota and eviction rules. A cache that writes a new entry every run, or a new copy per branch, will hit the quota and start evicting what is live.
- Look for: store usage near the limit, many entries with the same key on different refs, per-run keys, entries nothing reads any more.
- Move: replace instead of append (one overwritten reference per purpose), delete dead families after a design change.
- The same holds outside caches: container registries gaining an image per commit, release assets, preview environments and their databases, logs. Each needs a retention or cleanup rule that keeps every digest a release or rollback can still name and removes the rest, and previews are torn down when their change closes.

**Verify what the cache hands you.** After a restore that skips a setup step, assert the versions the job depends on. A hit that silently carries the wrong toolchain is worse than a miss.

## 4. Artifacts and promotion

**Build once, promote the same artifact.** What staging ran is byte for byte what production gets, identified by content digest. Rebuilding per environment proves nothing about the thing shipped.
- Look for: a build step in every environment's deploy, tags that can move, a production deploy from source.

**Artifacts have a purpose and an expiry.** Hand-offs between jobs live for hours or a day; release records live as long as a release may be made from them. Check size against the storage allowance before choosing retention.

## 5. Concurrency and landing

**Cancel superseded checks, never a running deploy.** A newer push makes older checks worthless: cancel them. A deploy in flight may be running a migration: let it finish and queue the newest behind it.
- Look for: one concurrency setting for both, cancellation enabled on the deploy path, job timeouts shorter than the deploy's own wait.

**Keep the main line green by construction.** Either a merge queue tests the merged result, or changes must be up to date with the main line before merging. Without one of these, two green changes can combine into a red main line.
- When changes arrive in bursts and no queue is available, an up-to-date rule makes every merge invalidate the others. Mitigations in order: make re-checks of identical code free (section 2), shorten the check, then consider a queue or a batching scheme.

**One command to land.** Rebase, local gate, push, open the change, wait for the verdict, merge. A scripted path is what people and agents will actually follow.

## 6. Deploy safety

**Deploys prove themselves.** Migrations run before traffic and are forward compatible with the previous version; readiness is checked before the new version takes traffic; a failed deploy stops the pipeline.

**There is a known way back.** Rolling back to the previous digest is one documented command, and it has been tried once. Schema changes follow expand then contract so a rollback does not meet a schema it cannot read.

**Production is promoted, not built.** Promotion names a digest that a green run on the main line recorded, checks it is the one staging ran, and marks the release only after production is healthy.

**Nothing that serves later runs sits in front of a deploy.** Cache refreshes, reports and housekeeping run after the deploy step and cannot fail the run.

## 7. Security

- **Least privilege by default:** read-only token unless a job needs more; secrets scoped to the environment that deploys; proposed changes never see deploy secrets.
- **Pin third-party steps** to an immutable reference, and prefer the vendor's lockfile mechanism where the plan offers one. Resolve the reference from the source itself (the commit a release tag points to), never from memory.
- **Short-lived credentials** (identity federation) over long-lived tokens where the target supports it.
- **Untrusted code is untrusted:** do not check out or execute a proposed change in a context that holds secrets or can write shared caches.
- **Scan for secrets and known vulnerabilities** somewhere cheap that always runs.
- **Provenance** when the project distributes artifacts to others; for a single private service, weigh it against the plan's limits.

## 8. Cost

**Know the bill before optimising it.** Read the vendor's current pricing: unit, rounding, included allowance, what larger or smaller runners cost, storage. On vendors that round each job up to a whole unit, a 10 second job costs as much as a 59 second one and a job at 61 seconds costs double.

**Pay for wall time on purpose.**
- Fold tiny jobs into a neighbour unless a cheaper runner class makes them worthwhile. A separate scoping or verdict job earns its place once the check is split into several jobs, or once skipped runs are a visible share of all runs; before that, do the scoping as the first step of the one check job.
- Put light work (scoping, verdicts, linting, scans) on the cheapest class that can do it, and watch its limits (time caps, no containers).
- Keep each job comfortably below a billing boundary; a job that hovers at the line pays the next unit on every slow run.
- Parallelism trades money for time. State the trade and let the user choose.

**Timeouts everywhere.** A hung job should cost minutes, not the vendor's default maximum. Size a deploy job's timeout above the deploy tool's own wait.

## 9. Reliability

**Determinism before retries.** Controlled clocks, isolated data per test, pinned toolchains. A retry hides a bug and doubles the bill; if retries exist, they come with detection and a quarantine rule.

**Runner noise is real.** Identical jobs vary by 20 to 30 percent between runs on shared runners. Design margins and read measurements with that in mind.

**Reproducible toolchains.** The versions that run locally, in CI and in production are pinned in one place and asserted, not assumed.

## 10. Feedback for people and agents

- **A local gate that mirrors CI** and runs its steps concurrently, so most failures never reach CI.
- **Do not repeat a passed gate.** If the same code already passed locally or remotely, say so and move on.
- **Failures explain themselves:** one line per step, full output only for what failed, a summary that names the failing steps and the command to reproduce them. The landing command prints it without a hunt through logs.
- **All failures in one pass,** so a fix cycle is one round trip, not one per failure.

## 11. Measurement

Track, from the vendor's own data: lead time from push to production, time per job and step, queue time, failure and cancellation share, re-runs per change, billed time per landed change, cache and artifact storage. Billed time per landed change is every billed unit in the window, failed and cancelled runs included, divided by the changes that reached the main line. Compare cold and warm runs separately, measure a redesigned pipeline only from the redesign onward, and state n with every figure: a single run is reported as one run, not as a typical value. Keep the measuring cheap and on demand (a script), and write the baseline into the pipeline record with its date and the run identifiers behind it.

## 12. Growing without rewrites

Start with the shape that survives growth, then add machinery at thresholds. The thresholds are starting points; replace them with the project's own once it has data.

| When this is true | Add this |
|---|---|
| Day one | The day-one shape in `greenfield.md` |
| A full check takes more than about 3 to 5 minutes | Split into parallel jobs by resource need |
| The full check exceeds about 2 minutes, or docs-only changes are a visible share | A scoping step, then its own cheap job once the check is split |
| The test job is the critical path, runs longer than about 3 to 4 minutes, and setup is under a quarter of it | Shard by measured time |
| The same code is checked more than once per change | Fingerprint-keyed reuse of the verdict |
| The deploy rebuilds what a check built | Hand the build over as an artifact |
| More than one deployable or package | Affected-only checks |
| Changes land in bursts and re-checks pile up | Merge queue, or batching if none is available |
| Billed time per change passes the budget | Cheaper runner classes for light jobs, merge tiny jobs, review retention |
| A flaky test blocks landing twice | Quarantine rule with an owner and an issue |
| Releases happen more than a few times a week | Rollback command rehearsed, smoke test after deploy |
| Registry or artifact storage grows every week | Retention rule by age or count that spares releasable digests |
