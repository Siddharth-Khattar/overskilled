# Traps

Failure modes that look fine in review and only show up in a real run. Read the section that matches what you are about to propose. A vendor name in brackets marks where a trap was observed: on another vendor treat it as a question to check, not as a fact. Unmarked traps are general.

## Verdicts and skips

- **A skipped required check can count as passing.** [GitHub Actions] A job whose dependency failed is skipped unless it is told to always run. If that job is the required status, the change merges with failed checks. The verdict job must always run and must fail on any result it did not expect.
- **A filtered-out workflow leaves a required check pending forever.** [GitHub Actions] Decide scope inside a job that always runs, not in the trigger.
- **"Skipped by design" and "skipped because something broke" look identical.** The verdict needs the scoping decision as an input and must compare each job's result against what that decision implies.
- **Skip conditions that are true on a missing value.** Write them so an empty or absent output means "run everything". Test the condition with the output unset.
- **Documentation patterns that are too broad.** "Any Markdown file" matched test fixtures that a check reads. List what a docs pattern matches and confirm no check reads any of it.
- **Diff-based skipping misses intermediate commits.** When runs are cancelled or coalesced, "what changed in this push" is not "what changed since the last proven state". Compare against the last state that was actually proven.

## Reusing results

- **Proofs can be planted.** A change that is never merged can edit the check definition to upload a passing record, with a hand-made build, for someone else's code. Bind a record to the source of the run that wrote it, and accept it only when that source has the same fingerprint.
- **Only the verdict may write the proof.** If an earlier job writes it, a run whose later job failed, or was re-run partially, can leave a valid-looking proof behind.
- **A build is reusable only if it is a pure function of the fingerprinted inputs.** Look for commit hashes, timestamps, environment values and absolute paths baked into the output.
- **Hidden files drop out of artifacts by default.** [GitHub Actions] A build that later gains a dotfile would ship without it.
- **Re-running a run can collide with its own artifacts,** or leave two with the same name. Decide overwrite behaviour explicitly and check what a consumer gets.
- **A fingerprint command that fails inside a string can produce a constant key.** A memo keyed on that constant then skips everything forever. Assign each computed value on its own, fail on error, and validate the key's format before trusting it.

## Caches

- **Caches are scoped.** [GitHub Actions] A cache saved by a proposed change is visible only to that change, so "every branch saves" means one copy per branch and no sharing. Save from the main line.
- **A renamed key is a cold cache everywhere** until the main line has saved under the new name. The first runs after a cache change are not representative; measure again once warm.
- **Any input in the key busts the cache when it changes.** A manifest in the key means a script-only edit to it reinstalls everything. Narrowing the key may skip a real verification the installer performs: weigh it, do not assume.
- **A hit can carry the wrong tool.** A step that runs "only on a miss" (installing a pinned package manager, for example) leaves hits on whatever the runner image ships. Key the tool's version into the entry and assert versions after restore.
- **Several jobs racing to save one key:** the first writer wins [GitHub Actions: entries are immutable]. If jobs can differ in what they would save, the entry's contents do not follow from its key.
- **A save can silently write nothing.** [GitHub Actions] Paths that leave the workspace and step-level overrides of runner-defined variables were ignored with at most a warning. After the first run of any cache change, confirm in the save step's log and in the stored entry's size that the expected paths were saved.
- **Cancelled main-line runs can starve the only writer.** If runs on the main line cancel each other in a burst, the job that saves caches or records proofs may never finish and every change stays cold. Put the save where it is not cancelled, or confirm saves still happen during bursts.
- **Layer caches can grow without bound** when every build exports new blobs. Prefer a single reference that is overwritten, and look at storage after a week.
- **Compression or format changes on cache export can leak into the shipped image** [BuildKit] when a later build reuses a cached layer. Keep cache settings from changing what is pushed.

## Deploys

- **Cancelling superseded runs can kill a migration.** If one concurrency rule covers checks and deploys, a newer push interrupts a deploy in flight.
- **A job timeout is a cancellation.** A deploy job whose timeout is shorter than its setup plus the deploy tool's own wait will be killed mid-deploy on a slow day.
- **Continue-on-error does not cover the job's own timeout.** Give an optional step after a deploy its own short timeout, or a stall there cancels the job and turns a successful deploy into a red run.
- **Queue order is not guaranteed.** With several runs waiting, the newest is not always the one that runs last. Do not promise ordering the vendor does not give.
- **Housekeeping in front of the deploy delays every release** it does not serve. Move it behind.
- **Cold dependencies of staging** (a paused database, a scaled-to-zero service) fail the first deploy after a quiet period. Size timeouts for the cold case and document the retry.

## Billing and measurement

- **Per-job rounding** makes many small jobs expensive and makes a job just over a boundary cost a whole extra unit. Recompute the bill per job, not from total duration.
- **A split that looks free can cost more.** Three parallel jobs each pay setup and each round up. Do the arithmetic before promising a saving.
- **Cheap runner classes have limits** (time caps, a single core, no container runtime, slower cache restores). A job that grows will hit them.
- **One run is not a measurement.** Shared runners vary by 20 to 30 percent. Report ranges and say which runs were cold.
- **Usage counters lag.** After deleting caches or artifacts, the list is accurate before the usage figure is.
- **A spending limit of zero stops the pipeline** [GitHub, private repositories] when the allowance runs out. Project the month from current burn and say so.

## Process

- **Pipeline changes that run only after merge cannot be tested before merge.** Review them line by line, watch the first run, and be ready to fix forward.
- **Fix-forwards skip review** exactly when judgement is weakest. Unless the main line is actually broken, review first.
- **Docs that quote measured numbers go stale with every run.** Record ranges with dates and run identifiers, and stop chasing the last second.
- **A landing script that reads the newest status can read a stale one** after a re-run, when the verdict job is the last to start. Read the state from the run, not from the status.
