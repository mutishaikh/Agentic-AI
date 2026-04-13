from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path


@dataclass(slots=True)
class JobPosting:
    """Normalized representation of a job posting."""

    id: str
    title: str
    company: str
    location: str
    url: str
    description: str
    posted_at: datetime | None = None


@dataclass(slots=True)
class CandidateProfile:
    """User profile used to tailor CVs and application letters."""

    full_name: str
    email: str
    research_summary: str
    skills: list[str]
    publications: list[str]
    achievements: list[str] = field(default_factory=list)
    preferred_keywords: list[str] = field(default_factory=list)
    base_cv_path: Path = Path("app/job_agent/base_cv.md")


@dataclass(slots=True)
class ApplicationArtifact:
    """Output bundle generated for a specific job posting."""

    job_id: str
    folder: Path
    cv_path: Path
    cover_letter_path: Path
    application_answers_path: Path
