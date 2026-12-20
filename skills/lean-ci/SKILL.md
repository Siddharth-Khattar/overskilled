---
name: lean-ci
description: Designs, audits and speeds up CI and delivery pipelines (checks, builds, caches, deploys, releases) on any stack and any CI vendor, so they are fast, cheap and safe without checking less. Use when setting up CI or deployment for a new project or before writing its first workflow file; when someone says CI or deploys are slow, flaky, expensive, burning minutes or storage, or that time to production is too long; when adding or restructuring a workflow, job, cache or deploy step; or when asked to review or audit a pipeline. Not for fixing a single failing test or lint error, or for answering one CI syntax question, unless a pipeline review is asked for.
---

# Lean CI

Make the path from a change to production as short and as cheap as it can be without letting anything unproven through.

## How to hold this skill

- **Direction, not template.** The principles below are a default direction. The repository, the measurements and the user's answers decide what applies. When you set a principle aside, say which one and why.
- **Facts from the repo, decisions from the user.** Look up everything that can be looked up. Ask only what is the user's to decide: money, risk, who may merge, where and how it deploys, where the project is headed.
- **Estimates are hypotheses.** A change is done when real runs show the number. Until then, call it an estimate.
- **Right shape, least machinery.** Prefer the smallest pipeline whose shape can grow without a rewrite. Add machinery when a measured threshold is crossed, not before.
- **Never trade away proof.** Speed and cost come from not repeating proven work and from running in parallel, never from checking less. Anything that decides "skip this" or "deploy this" fails closed: on doubt, run everything.
- **Ask each time, even inside an approved stage:** repository visibility, spending limits and paid runner classes, branch protection and required statuses, secrets and deploy credentials, production deploy configuration, and deleting caches, artifacts or images. Name the item and its effect, then wait.

**Scope from the request.** `audit`, "just look", "don't change anything yet" and the like mean report only. A named area (`caching`, `deploy`, `cost`) narrows the work to it.

**When no one can answer** (a non-interactive run): take the recommended option for every open question and list those as assumptions at the top of the report. Write the rounds you would have asked into the report so they can be answered later. You may prepare changes on a branch; land nothing, change no settings, and do none of the ask-each-time items.

## Process

Work through the steps in order. Interview rounds sit inside steps 3 to 5 as marked.

### 1. Scout

Read the repository and the CI system before forming any opinion. Follow `references/scouting.md` and fill its facts sheet.

- If the project has a pipeline record from an earlier run, read it first. Its decisions stand unless the facts contradict them, and its baseline is what you measure against.
- Read pipeline definitions, local gates and hooks, build and deploy config, branch rules, and project docs that state constraints.
- Measure real history where the host allows it: time per job and step, billed time, queue time, failure and cancellation share, re-runs per change, cache and artifact storage. For GitHub Actions run `scripts/gha_run_stats.py` from this skill's folder (in Claude Code: `python3 "${CLAUDE_SKILL_DIR}/scripts/gha_run_stats.py" --limit 200`). Run it, do not read it; it needs Python 3.9+ and a signed-in `gh`. For other vendors see `references/vendors.md`.
- Look up current vendor documentation for prices, runner sizes, limits and syntax before relying on them. They change, and memory of them is often wrong.
- When the host cannot be reached or there is no history, do not loop: mark those rows unknown, estimate from the definitions as scouting.md describes, and carry "measure after the first runs" into the plan.

Done when: every row of the facts sheet is filled or marked unknown with the reason, and each figure names its source.

### 2. Classify

Decide the situation from the facts sheet, not from the user's wording. Checks and delivery can be in different modes.

- **Greenfield:** no pipeline definitions, or ones that have never run green. Design with `references/greenfield.md`.
- **Brownfield:** a pipeline that is in use, whether or not you can read its history. Diagnose what exists and keep what already works.
- **In between:** a young pipeline in a repository that is clearly about to grow. Diagnose what exists, then design the missing parts.

Done when: you can state the mode in one sentence with its evidence.

### 3. Interview: priorities and flow

Run rounds 1 and 2 from `references/interview.md`: priorities, limits, where the project is headed, and how changes and releases should flow. One round is up to four multiple-choice questions, recommended option first, each grounded in something scouting found. Skip what the repository, the pipeline record or an earlier answer settles.

Done when: priorities, budget, risk appetite, direction and flow are settled or defaulted.

### 4. Diagnose or design

Brownfield: compare the facts sheet with `references/principles.md`; read the sections that match what you found, not the whole file. Greenfield: `references/greenfield.md` is the design; open principles.md only for a choice it leaves open. In both, before proposing anything that skips work, reuses results, caches or touches deploys, read the matching section of `references/traps.md`.

For each finding record: what happens today with its evidence, the change, the expected gain in wall time and billed time, the risk, and how the gain will be measured. A tuned pipeline may yield few findings or none. Say so and list what is sound; do not pad the list with marginal items to have something to report.

Rank by gain over risk. Safety defects come first regardless of gain: a pipeline that can ship unproven code or interrupt a deploy is fixed before it is made faster.

Then put the trade-offs the diagnosis exposed to the user as round 3, with the measured or estimated cost of each side.

Done when: every finding has evidence and a measurement plan, each open trade-off is answered or defaulted, and what you checked and found sound is listed too.

### 5. Plan and go-ahead

Present the plan with `references/report.md`: summary first, findings grouped by lever, then a staged order in which each stage is small enough to land and measure alone. A default order:

1. Safety and configuration-only wins.
2. Stop repeating work.
3. Parallelise and trim.
4. Measure, then decide on anything still marginal.

Say plainly what will cost more, what could get worse, and what you ruled out and why. Use round 4 only for scope or order questions still open. Wait for a go-ahead before changing anything, unless it was already given or this is an audit.

Done when: the user has approved a stage, or the report is delivered. An audit ends here: steps 6 and 7 do not apply, though you may offer to write the pipeline record.

### 6. Change in small proven steps

For each approved stage:

1. Implement on a branch using the project's own conventions and landing flow. Do not invent a second way to land.
2. Get an independent review of anything that decides what is skipped, reused or deployed: the user, or a fresh agent given only the diff, the relevant principles and traps. These are the places where a mistake ships unchecked code. Fix or reject each finding with a reason before landing.
3. Land it, then follow the first real runs. A pipeline change that only runs after merge cannot be tested before merge: reason about it line by line, watch its first run, and fix forward only if the main line is broken; otherwise review the fix first.
4. Measure from the vendor's own data with the same method as the baseline. Separate cold-cache runs from warm ones. Aim for at least three warm runs per scenario and report the range; say so when you have fewer.

Done when: the stage's claims are confirmed or refuted by real runs, and anything that got slower or dearer is stated.

### 7. Report and record

Close with the before and after table from `references/report.md`: measured figures, what got worse, what is still unmeasured.

Then update the project's pipeline record: the decisions the user made, the current shape, the baseline with dates and run identifiers, the growth triggers. Use the place the project already keeps such notes, edit in place, and replace superseded figures instead of appending. If there is no such place, ask once whether to create one.

Done when: the record matches what the pipeline actually does, and running this skill again on the same repository would ask no question that is already answered there.

## The principles on one screen

Detail, reasons, usual fixes and growth thresholds are in `references/principles.md`.

1. **One definition of the checks**, used for changes and for the main line, mirrored by one local command.
2. **Cheap and decisive first.** Checks that fail in seconds run before checks that take minutes; independent checks run side by side and all report.
3. **Never prove the same thing twice.** Identical code already proven is not re-checked; a build already made is not made again; a docs change does not run code checks.
4. **Skipping fails closed.** Every skip rule has an "in doubt, run it all" branch, and proofs cannot be forged or inherited from different code.
5. **One required verdict** with a stable name. It fails, never skips, when anything it depends on did not pass.
6. **Cache what is expensive to rebuild and exact to key.** One writer; nothing accumulates, in caches, artifacts, registries or environments.
7. **Build once, promote the same artifact** through every environment.
8. **Cancel superseded checks, never a running deploy.**
9. **Deploys prove themselves** with migrations, health checks and a known way back.
10. **Least privilege.** Secrets only where a deploy needs them, third-party steps pinned, untrusted code never sees secrets.
11. **Pay for wall time on purpose.** Know how the vendor bills; size, split and merge jobs against it.
12. **Failures explain themselves** to a person or an agent in one pass.
13. **Measure continuously.** Lead time, cost per change and failure share are tracked, not remembered.

## What this skill does not do

It does not write the project's tests, choose its hosting, or redesign its application. When a finding depends on one of those, name it and leave the decision with the user.
