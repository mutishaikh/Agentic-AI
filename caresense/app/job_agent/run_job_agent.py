from __future__ import annotations

import argparse
import json
import time
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from .application_agent import ApplicationAgent
from .linkedin_source import LinkedInJobSource
from .models import CandidateProfile, JobPosting


def load_profile(path: Path) -> CandidateProfile:
    payload = json.loads(path.read_text(encoding="utf-8"))
    payload["base_cv_path"] = Path(payload.get("base_cv_path", "app/job_agent/base_cv.md"))
    return CandidateProfile(**payload)


def seconds_until_next_run(hour: int, tz_name: str) -> float:
    now = datetime.now(ZoneInfo(tz_name))
    next_run = now.replace(hour=hour, minute=0, second=0, microsecond=0)
    if next_run <= now:
        next_run = next_run + timedelta(days=1)
    return (next_run - now).total_seconds()


def load_seen_job_ids(state_path: Path) -> set[str]:
    if not state_path.exists():
        return set()
    payload = json.loads(state_path.read_text(encoding="utf-8"))
    return set(payload.get("seen_job_ids", []))


def save_seen_job_ids(state_path: Path, seen_job_ids: set[str]) -> None:
    state_path.parent.mkdir(parents=True, exist_ok=True)
    state_path.write_text(json.dumps({"seen_job_ids": sorted(seen_job_ids)}, indent=2), encoding="utf-8")


def score_job(profile: CandidateProfile, job: JobPosting) -> int:
    text = f"{job.title}\n{job.description}".lower()
    score = 0
    for skill in profile.skills:
        if skill.lower() in text:
            score += 3
    for keyword in profile.preferred_keywords:
        if keyword.lower() in text:
            score += 2
    return score


def run_once(
    profile_path: Path,
    keywords: str,
    location: str,
    limit: int,
    output_dir: Path,
    state_path: Path,
    top_n: int,
) -> int:
    profile = load_profile(profile_path)
    source = LinkedInJobSource()
    app_agent = ApplicationAgent(output_dir=output_dir)

    seen_job_ids = load_seen_job_ids(state_path)
    jobs = source.search_postdoc_jobs(keywords=keywords, location=location, limit=limit)

    fresh_jobs = [job for job in jobs if job.id not in seen_job_ids]
    ranked_jobs = sorted(fresh_jobs, key=lambda job: score_job(profile, job), reverse=True)
    selected_jobs = ranked_jobs[:top_n]

    if not selected_jobs:
        print("No new jobs found for this run.")
        return 0

    for job in selected_jobs:
        artifact = app_agent.generate(profile, job)
        print(f"Generated package for {job.title}: {artifact.folder}")
        seen_job_ids.add(job.id)

    save_seen_job_ids(state_path, seen_job_ids)
    print(f"Saved state with {len(seen_job_ids)} seen jobs at {state_path}")
    return len(selected_jobs)


def run_forever(
    profile_path: Path,
    keywords: str,
    location: str,
    limit: int,
    output_dir: Path,
    state_path: Path,
    top_n: int,
    run_hour: int,
    timezone: str,
) -> None:
    while True:
        wait_seconds = seconds_until_next_run(run_hour, timezone)
        print(f"Sleeping for {int(wait_seconds)} seconds until next run at {run_hour}:00 {timezone}.")
        time.sleep(wait_seconds)
        found = run_once(profile_path, keywords, location, limit, output_dir, state_path, top_n)
        print(f"Completed daily run. Tailored applications generated: {found}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Autonomous postdoc job application agent")
    parser.add_argument("--profile", type=Path, default=Path("app/job_agent/profile.sample.json"))
    parser.add_argument("--keywords", default="postdoctoral researcher machine learning")
    parser.add_argument("--location", default="United States")
    parser.add_argument("--limit", type=int, default=25)
    parser.add_argument("--top-n", type=int, default=5, help="Generate applications for top N matching jobs")
    parser.add_argument("--output-dir", type=Path, default=Path("app/job_agent/output"))
    parser.add_argument("--state-path", type=Path, default=Path("app/job_agent/state/seen_jobs.json"))
    parser.add_argument("--hour", type=int, default=8, help="Daily run hour in 24h format")
    parser.add_argument("--timezone", default="America/New_York")
    parser.add_argument("--once", action="store_true", help="Run immediately once and exit")
    args = parser.parse_args()

    if args.once:
        run_once(
            args.profile,
            args.keywords,
            args.location,
            args.limit,
            args.output_dir,
            args.state_path,
            args.top_n,
        )
    else:
        run_forever(
            args.profile,
            args.keywords,
            args.location,
            args.limit,
            args.output_dir,
            args.state_path,
            args.top_n,
            args.hour,
            args.timezone,
        )
