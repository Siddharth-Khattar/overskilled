# Writing a skill for this repository

This guide is for anyone adding or revising a skill here, person or agent. The skills in this collection cover unrelated jobs, so it says nothing about what a skill should be about, only how to write one that an agent picks up at the right moment and then follows well. It builds on the [Agent Skills specification](https://agentskills.io/specification) and the [Claude Code skills docs](https://code.claude.com/docs/en/skills).

## Layout

Each skill lives in `skills/<name>/`, and the folder name has to equal the `name` field: lowercase letters, digits and single hyphens, at most 64 characters. `SKILL.md` is the only required file. Next to it a skill may have:

- `references/` for longer material the agent reads only when it needs it. Keep these one level deep and point to each one from `SKILL.md` with a reason to open it ("read `references/rollback.md` before touching a production deploy"), since a file nobody is sent to never gets read. Once a reference passes about 100 lines, give it a short table of contents at the top.
- `scripts/` for work that should come out the same every time. Say in `SKILL.md` whether the agent should run a script or read it, and have scripts fail with errors that say what went wrong and what to do.
- `assets/` for templates and other files the skill copies or fills in.

## Frontmatter and the description

Keep the frontmatter to `name` and `description` unless a skill truly needs more, because the extra fields are agent-specific and a lean header keeps the skill portable.

The description decides whether the skill ever runs, so it deserves more care than its length suggests. Write it in the third person, lead with the main use, and say both what the skill does and when to reach for it, in the words people actually use when they need it. It can be at most 1,024 characters. When there are near-misses, requests that sound related but belong elsewhere, add a short "Not for..." clause. Leave the workflow out: an agent that reads a summary of the steps may follow that summary and never open the body.

## The body

`SKILL.md` has to stay under 500 lines, and most skills need far fewer. Write it in the imperative and assume a capable model, so there's no need to explain what it already knows. A useful test is whether each sentence changes what the agent does; if not, cut it. Where behaviour could reasonably go either way, add a brief reason, since a reason lets the agent handle the case you didn't foresee. Say what to do rather than what to avoid, and keep prohibitions for real guardrails. Pick one term for each thing and stick with it. Anything that may change, such as versions, prices or limits, should be stated as of a date or looked up at run time rather than presented as permanent.

Break the process into steps that each end in a condition someone could check. The skill should finish with evidence (a command's output, a diff, a measured time) rather than a claim that the work is done.

## Working with the user

A skill should read the repository before it asks anything, and only ask the user for decisions it can't discover. Each question offers the recommended option first and has a default, and the skill defines what happens when nobody is there to answer, so it can still run unattended.

## Staying general

Skills here have to work across stacks and setups they weren't written on. Describe principles and capabilities rather than naming tools, label any example with the ecosystem it comes from, and keep vendor-specific detail in its own clearly marked section or reference file so it's easy to swap or skip.

## Freedom and safety

Match how much latitude you give to how much a mistake costs. Where errors are cheap and easy to undo, leave room for judgement; where they're costly, give exact instructions. Name the actions that always need the user's go-ahead first, such as deleting data, force-pushing or changing production.

A skill will be run more than once on the same project, so make re-runs idempotent: read what an earlier run wrote and replace it instead of appending a second copy.

## Testing before trusting

A skill isn't finished when it reads well. Give it to a fresh agent with no memory of how it was written and have it run the skill on at least two different repositories or situations, then ask where the instructions were unclear or forced a guess. Revise, and repeat until those reports come back clean. Check the description separately too: try a handful of realistic requests that should trigger the skill and a few near-misses that shouldn't, and adjust the wording until both behave.

When the skill is ready, add its row to the table in the README.
