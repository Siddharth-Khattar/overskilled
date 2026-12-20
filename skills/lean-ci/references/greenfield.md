# Greenfield design

A new project needs a pipeline with the right shape and almost no machinery. The shape is what is expensive to change later; machinery is cheap to add when a measurement asks for it.

## Day-one shape

Build these in from the first workflow file, whatever the stack. Each is small now and painful to retrofit.

1. **One check definition, reused.** A single definition holds the checks. The trigger for proposed changes and the trigger for the main line both call it.
2. **One local command** that runs the same check commands concurrently and prints one line per step, with full output only for failures. Call the project's own scripts from both places so there is one source of truth. Whether a git hook runs it automatically is the user's choice; ask.
3. **One required status with a stable name.** On day one the single check job carries that name. Require only this status and leave triggers unfiltered so it always reports. When jobs split later, a final always-run job takes over the name and merge rules do not change.
4. **Scoping inside the pipeline, when it pays.** If documentation-only changes will be common, make the first step of the check job decide what the change touches and skip the code steps. A separate scoping job waits until the check is split.
5. **Cheap checks before expensive ones,** independent ones side by side. On day one this is often a single job with ordered steps; keep the steps independent so they can be split later without rewriting them.
6. **Dependency cache when there is something to cache.** Keyed exactly, written from the main line only, restored everywhere. With no dependencies yet, or a toolchain action that already caches, add nothing and note the trigger.
7. **Build once.** The artifact a check built is the one deployed, identified by digest. Never build the same thing in two jobs: until a registry or a deploy exists, build in one job at a fixed output path so the hand-off can be added without moving it.
8. **A deploy that cannot be cancelled,** separated from checks that can.
9. **Secrets only in the deploy environment;** third-party steps pinned; read-only token by default.
10. **Timeouts on every job,** sized from the first few runs.
11. **A pipeline record:** a short section in the project's engineering doc with the decisions from the interview, the shape, and the first measured baseline.

## What to leave out on day one

Add these when the threshold in the growth table of `principles.md` is crossed, not before:

- Test sharding, affected-only checks, remote build caches.
- Fingerprint-keyed reuse of results across changes.
- Several runner classes.
- Merge queues or batching.
- Preview environments, progressive rollout, automated rollback.
- Dashboards. A measuring script run on demand is enough.

Say in the plan which of these you left out and what would trigger each. That list is what keeps the pipeline from being rigid: growth is a set of known additions, not a redesign.

## Designing it

1. From the interview: vendor, environments, release style, priorities, budget.
2. From the repository: the real commands for format, lint, type or compile checks, tests and build. If a command does not exist yet, the pipeline calls a script that will hold it; do not invent tool choices the project has not made.
3. Look up the vendor's current syntax, runner classes, prices, cache scoping and concurrency semantics before writing definitions.
4. Write the definitions in the smallest form that has the day-one shape. Prefer the project's own scripts over logic inside pipeline files: scripts run locally, can be tested and survive a vendor change.
5. Prove it: run the pipeline on a trivial change, a documentation-only change and a deliberately failing change. Confirm the verdict is red when a check fails, the documentation path is fast, and the artifact deployed is the one built. When the pipeline cannot run yet (no remote, no access), prove what can be proven locally: run the check script, and exercise the scoping and verdict logic as plain scripts with sample inputs, including empty and malformed ones. Say what remains unproven.
6. Record the baseline and the growth triggers.

## Fit to the project

The shape is constant; the content is the project's.

- A library has no deploy: "build once" means the package artifact that gets published.
- A static site may deploy on every merge with no staging; the verdict and non-cancellable deploy still apply.
- A monorepo needs affected-only scoping earlier; keep one verdict across all of it.
- A mobile or desktop app has slow, costly builders: put everything that can run on a cheap runner first and gate the expensive build behind it.
- Infrastructure code deploys by plan and apply: the plan is the artifact; apply consumes the reviewed plan, not a fresh one.
- Data or machine learning work may have checks that take hours: keep them out of the required verdict, run them on a schedule or before release, and keep the fast checks honest.
