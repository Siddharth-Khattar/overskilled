#!/usr/bin/env python3
"""Summarise recent GitHub Actions history for a repository: where wall time and job-minutes go.

Read-only. Needs Python 3.9+ and the `gh` CLI, signed in. Run it inside the repository or pass --repo.

Job-minutes are each job's duration rounded up to a whole minute, the way GitHub bills hosted
runners. They are not money: rates differ by runner label, so multiply per label using the
vendor's current price list. Wall time and percentiles use each run's latest attempt; job-minutes
count every attempt.
"""

from __future__ import annotations

import argparse
import collections
import concurrent.futures
import datetime as dt
import json
import math
import re
import subprocess
import sys


def gh(*args: str) -> str:
    try:
        result = subprocess.run(["gh", *args], capture_output=True, text=True)
    except FileNotFoundError:
        raise RuntimeError("the gh CLI was not found; install it and run `gh auth login`") from None
    if result.returncode != 0:
        raise RuntimeError(f"gh {' '.join(args)} failed: {result.stderr.strip()}")
    return result.stdout


def parse_time(value: str | None) -> dt.datetime | None:
    if not value:
        return None
    moment = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    return moment if moment.tzinfo else moment.replace(tzinfo=dt.timezone.utc)


def seconds(start: str | None, end: str | None) -> float | None:
    began, ended = parse_time(start), parse_time(end)
    if began is None or ended is None:
        return None
    return max(0.0, (ended - began).total_seconds())


def percentile(values: list[float], fraction: float) -> float:
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, round(fraction * (len(ordered) - 1)))] if ordered else 0.0


def spread(values: list[float]) -> dict:
    return {"n": len(values), "p50": round(percentile(values, 0.5)), "p90": round(percentile(values, 0.9)), "max": round(max(values))}


def job_minutes(duration: float) -> int:
    return max(1, math.ceil(duration / 60))


def key_family(name: str) -> str:
    """Collapse hashes, digests and long numbers so entries of one purpose group together."""
    collapsed = re.sub(r"sha256:[0-9a-f]+|[0-9a-f]{12,}|#\d+|\d{6,}", "*", name)
    return re.sub(r"(-\*)+$", "-*", collapsed)[:60]


def fetch_runs(repo_args: list[str], limit: int, since: str | None, until: str | None) -> list[dict]:
    fields = "databaseId,workflowName,event,headBranch,conclusion,createdAt,attempt"
    created = []
    if since and until:
        created = ["--created", f"{since}..{until}"]
    elif since:
        created = ["--created", f">={since}"]
    elif until:
        created = ["--created", f"<{until}"]
    runs = json.loads(gh("run", "list", *repo_args, "--limit", str(limit), *created, "--json", fields))
    lower, upper = parse_time(since), parse_time(until)

    def in_window(run: dict) -> bool:
        created_at = parse_time(run["createdAt"])
        if created_at is None:
            return False
        return (lower is None or created_at >= lower) and (upper is None or created_at < upper)

    return [run for run in runs if in_window(run)]


def fetch_lines(path: str, jq: str) -> list[dict]:
    raw = gh("api", "--paginate", path, "--jq", jq)
    return [json.loads(line) for line in raw.splitlines() if line.strip()]


def summarise(runs: list[dict], jobs_by_run: dict[int, list[dict]]) -> dict:
    outcomes: collections.Counter = collections.Counter()
    minutes: collections.Counter = collections.Counter()
    job_seconds: dict[tuple, list[float]] = collections.defaultdict(list)
    step_seconds: dict[tuple, list[float]] = collections.defaultdict(list)
    run_wall: dict[tuple, list[float]] = collections.defaultdict(list)
    queue: list[float] = []
    runs_per_branch: collections.Counter = collections.Counter()

    for run in runs:
        workflow, event = run["workflowName"], run["event"]
        outcomes[(workflow, event, run["conclusion"] or "in_progress")] += 1
        if event == "pull_request":
            runs_per_branch[(workflow, run["headBranch"])] += 1
        ran = [job for job in jobs_by_run.get(run["databaseId"], []) if job.get("runner_name") and job.get("completed_at")]
        latest = [job for job in ran if job.get("run_attempt", run["attempt"]) == run["attempt"]]

        for job in ran:
            duration = seconds(job["started_at"], job["completed_at"]) or 0.0
            runner = (job.get("labels") or ["unknown"])[0]
            minutes[(workflow, job["name"], runner, job["conclusion"] or "unknown")] += job_minutes(duration)

        if run["conclusion"] == "success" and latest:
            starts = [moment for job in latest if (moment := parse_time(job["started_at"])) is not None]
            ends = [moment for job in latest if (moment := parse_time(job["completed_at"])) is not None]
            if starts and ends:
                run_wall[(workflow, event)].append((max(ends) - min(starts)).total_seconds())

        for job in latest:
            waited = seconds(job.get("created_at"), job["started_at"])
            if waited is not None:
                queue.append(waited)
            if job["conclusion"] != "success":
                continue
            runner = (job.get("labels") or ["unknown"])[0]
            job_seconds[(workflow, job["name"], runner)].append(seconds(job["started_at"], job["completed_at"]) or 0.0)
            for step in job.get("steps", []):
                spent = seconds(step.get("started_at"), step.get("completed_at"))
                if step.get("conclusion") == "success" and spent is not None:
                    step_seconds[(workflow, job["name"], step["name"])].append(spent)

    by_runner: collections.Counter = collections.Counter()
    wasted_by_runner: collections.Counter = collections.Counter()
    for (_, _, runner, conclusion), amount in minutes.items():
        by_runner[runner] += amount
        if conclusion in ("failure", "cancelled"):
            wasted_by_runner[runner] += amount
    created = sorted(run["createdAt"] for run in runs)
    identifiers = sorted(run["databaseId"] for run in runs)

    return {
        "runs": len(runs),
        "window": {"first_created": created[0], "last_created": created[-1], "min_run_id": identifiers[0], "max_run_id": identifiers[-1]} if runs else {},
        "outcomes": [{"workflow": w, "event": e, "conclusion": c, "runs": n} for (w, e, c), n in sorted(outcomes.items())],
        "run_wall_seconds_green": [{"workflow": w, "event": e, **spread(v)} for (w, e), v in sorted(run_wall.items())],
        "job_minutes_by_runner": dict(by_runner),
        "job_minutes_failed_or_cancelled_by_runner": dict(wasted_by_runner),
        "job_minutes_by_job": [
            {"workflow": w, "job": j, "runner": r, "conclusion": c, "minutes": m}
            for (w, j, r, c), m in sorted(minutes.items(), key=lambda item: -item[1])
        ],
        "job_seconds_green": [
            {"workflow": w, "job": j, "runner": r, **spread(v)}
            for (w, j, r), v in sorted(job_seconds.items(), key=lambda item: -percentile(item[1], 0.5))
        ],
        "step_seconds_green": [
            {"workflow": w, "job": j, "step": s, **spread(v)}
            for (w, j, s), v in sorted(step_seconds.items(), key=lambda item: -percentile(item[1], 0.5))
            if percentile(v, 0.9) >= 3
        ],
        "queue_seconds": spread(queue) if queue else {},
        "check_runs_per_workflow_and_branch": dict(sorted(collections.Counter(runs_per_branch.values()).items())),
    }


def storage(repo_path: str, default_branch: str) -> dict:
    now = dt.datetime.now(dt.timezone.utc)
    caches = fetch_lines(f"{repo_path}/actions/caches?per_page=100", ".actions_caches[]")
    families: dict[str, dict] = collections.defaultdict(lambda: {"entries": 0, "bytes": 0, "default_branch": 0, "other_refs": 0, "idle_days": []})
    for entry in caches:
        family = families[key_family(entry["key"])]
        family["entries"] += 1
        family["bytes"] += entry["size_in_bytes"]
        family["default_branch" if entry.get("ref") == f"refs/heads/{default_branch}" else "other_refs"] += 1
        accessed = parse_time(entry.get("last_accessed_at"))
        if accessed is not None:
            family["idle_days"].append((now - accessed).total_seconds() / 86400)
    cache_rows = [
        {
            "family": name,
            "entries": data["entries"],
            "megabytes": round(data["bytes"] / 1e6, 1),
            "on_default_branch": data["default_branch"],
            "on_other_refs": data["other_refs"],
            "days_since_newest_read": round(min(data["idle_days"]), 1) if data["idle_days"] else None,
        }
        for name, data in sorted(families.items(), key=lambda item: -item[1]["bytes"])
    ]

    artifacts = [item for item in fetch_lines(f"{repo_path}/actions/artifacts?per_page=100", ".artifacts[]") if not item["expired"]]
    artifact_families: dict[str, list[int]] = collections.defaultdict(list)
    for item in artifacts:
        artifact_families[key_family(item["name"])].append(item["size_in_bytes"])
    artifact_rows = [
        {"family": name, "entries": len(sizes), "megabytes": round(sum(sizes) / 1e6, 1)}
        for name, sizes in sorted(artifact_families.items(), key=lambda item: -sum(item[1]))
    ]
    return {
        "cache_megabytes": round(sum(entry["size_in_bytes"] for entry in caches) / 1e6, 1),
        "cache_entries": len(caches),
        "cache_families": cache_rows,
        "artifact_megabytes": round(sum(item["size_in_bytes"] for item in artifacts) / 1e6, 1),
        "artifact_count": len(artifacts),
        "artifact_families": artifact_rows,
    }


def print_report(summary: dict, store: dict, top: int) -> None:
    def rows(title: str, items: list[dict], columns: list[str]) -> None:
        print(f"\n## {title}")
        if not items:
            print("(none)")
            return
        print(" | ".join(columns))
        for item in items[:top]:
            print(" | ".join(str(item.get(column, "")) for column in columns))
        if len(items) > top:
            print(f"... {len(items) - top} more rows (raise --top or use --json)")

    window = summary["window"]
    print(f"# GitHub Actions history: {summary['runs']} runs")
    if window:
        print(f"Window: {window['first_created']} to {window['last_created']}, run ids {window['min_run_id']} to {window['max_run_id']}")
    print("Job-minutes (each job rounded up to a minute, all attempts; not money, rates differ by runner label):")
    print(f"  by runner label: {summary['job_minutes_by_runner']}")
    print(f"  of which failed or cancelled: {summary['job_minutes_failed_or_cancelled_by_runner']}")
    print(f"Queue seconds: {summary['queue_seconds']}")
    print(f"Pull request branches by number of runs of one workflow (2 or more means re-checks): {summary['check_runs_per_workflow_and_branch']}")
    rows("Runs by workflow, trigger and outcome", summary["outcomes"], ["workflow", "event", "conclusion", "runs"])
    rows("Green run wall time, first job start to last job end, latest attempt (seconds)", summary["run_wall_seconds_green"], ["workflow", "event", "n", "p50", "p90", "max"])
    rows("Green job duration (seconds)", summary["job_seconds_green"], ["workflow", "job", "runner", "n", "p50", "p90", "max"])
    rows("Slowest steps in green jobs (seconds)", summary["step_seconds_green"], ["workflow", "job", "step", "n", "p50", "p90", "max"])
    rows("Job-minutes by job and outcome", summary["job_minutes_by_job"], ["workflow", "job", "runner", "conclusion", "minutes"])
    print(f"\n## Storage\nCaches: {store['cache_megabytes']} MB in {store['cache_entries']} entries. Artifacts (not expired): {store['artifact_megabytes']} MB in {store['artifact_count']}.")
    rows("Cache families", store["cache_families"], ["family", "entries", "megabytes", "on_default_branch", "on_other_refs", "days_since_newest_read"])
    rows("Artifact families", store["artifact_families"], ["family", "entries", "megabytes"])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--limit", type=int, default=200, help="most recent runs to read within the window (default 200)")
    parser.add_argument("--since", help="only runs created at or after this ISO date or timestamp")
    parser.add_argument("--until", help="only runs created before this ISO date or timestamp")
    parser.add_argument("--repo", help="owner/name; defaults to the repository in the current directory")
    parser.add_argument("--top", type=int, default=15, help="rows to print per table (default 15)")
    parser.add_argument("--json", action="store_true", help="print every figure as JSON")
    args = parser.parse_args()

    repo_args = ["--repo", args.repo] if args.repo else []
    repo_path = f"repos/{args.repo}" if args.repo else "repos/{owner}/{repo}"
    try:
        default_branch = gh("repo", "view", *([args.repo] if args.repo else []), "--json", "defaultBranchRef", "--jq", ".defaultBranchRef.name").strip()
        runs = fetch_runs(repo_args, args.limit, args.since, args.until)
        if not runs:
            print("gha_run_stats: no runs in this window", file=sys.stderr)
            return 1
        if len(runs) == args.limit:
            print(f"gha_run_stats: read the newest {args.limit} runs; older runs in the window were not read (raise --limit)", file=sys.stderr)
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
            jobs = list(pool.map(lambda run: fetch_lines(f"{repo_path}/actions/runs/{run['databaseId']}/jobs?per_page=100&filter=all", ".jobs[]"), runs))
        summary = summarise(runs, {run["databaseId"]: job_list for run, job_list in zip(runs, jobs)})
        store = storage(repo_path, default_branch)
    except RuntimeError as error:
        print(f"gha_run_stats: {error}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps({"summary": summary, "storage": store}, indent=2))
    else:
        print_report(summary, store, args.top)
    return 0


if __name__ == "__main__":
    sys.exit(main())
