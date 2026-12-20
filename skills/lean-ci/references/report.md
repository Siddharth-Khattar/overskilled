# Report formats

Write for someone who will decide, not for someone who will re-derive. Summary first, plain words, every figure with its source. Use the user's medium: a chat reply for a small audit, a document or page when they ask for one.

## Plan (after diagnosis)

```markdown
# Pipeline review: <project>

**Verdict in three sentences.** What is already right, the two or three things that cost the most, and what is realistically achievable (state it as a factor with its conditions, never as a slogan).

## Assumptions and open questions
Only when no one could answer: each question that applied, its options, and the option assumed. Also what is prepared on a branch and what waits for a go-ahead.

## Today (measured, <n> runs, <dates>)
For a new project replace this section and Findings with "Proposed shape": the jobs, what each proves, what was left out and the trigger for adding it.

| Scenario | Wall time | Billed | Source |
|---|---|---|---|
| Full check on a code change | | | run ids |
| Docs-only change | | | |
| Merge to live on <environment> | | | |
| Change pushed to production | | | |

Where the time goes: the slowest three to five steps with seconds and share.

## Findings
Grouped by lever, ranked inside each group. One row each.

| ID | Finding and evidence | Change | Expected gain | Cost or risk | How it will be measured |
|---|---|---|---|---|---|

Safety defects come first and are marked as such.

## Already right, keep it
- ...

## Considered and not recommended
- Option, and the reason in one line.

## Decisions for you
Only decisions the interview has not settled, each with options and a recommendation.

## Order of work
1. Stage, what it contains, what "done" looks like in a measured number.
```

Label every expected gain as an estimate and say what it is derived from. Give n with each measured figure and leave a scenario's row as "not observed" when history holds no run of it. When there is little to find, the report is short: the measurements, what is sound, and the few items worth doing.

## Result (after changes)

```markdown
# Pipeline changes: <project>

**Outcome in two sentences,** including the honest factor and anything that got worse.

| Scenario | Before | After (warm) | After (cold) | Change |
|---|---|---|---|---|

- **Got worse:** ...
- **Unmeasured:** what has not run yet, and what would exercise it.
- **Caught in review:** defects found before landing, one line each.
- **Changes landed:** links.
```

Separate what you measured from what an implementer reported, and say which is which.

## Pipeline record

Kept in the project, in the place it already uses for engineering decisions. Replace superseded content; do not append a history.

```markdown
## Pipeline

**Shape:** one paragraph: check definition, jobs, verdict, deploy path.

**Decisions** (date, who decided)
- Priority: ...
- Budget and limits: ...
- Landing and merge rules: ...
- Environments and release: ...
- Trade-offs accepted: ...
- Declined, do not propose again: ...

**Baseline** (date, run ids)
- Full check: ...
- Deploy: ...
- Billed per landed change: ...

**Growth triggers**
- When <measured condition>, add <thing>.

**Known gaps**
- Unmeasured or deferred items.
```
