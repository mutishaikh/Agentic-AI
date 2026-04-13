from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path

from .models import ApplicationArtifact, CandidateProfile, JobPosting


class ApplicationAgent:
    """Creates tailored CV, cover letter, and application-answer artifacts."""

    def __init__(self, output_dir: Path) -> None:
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate(self, profile: CandidateProfile, job: JobPosting) -> ApplicationArtifact:
        safe_job_id = re.sub(r"[^a-zA-Z0-9_-]", "-", job.id)
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        folder = self.output_dir / f"{timestamp}_{safe_job_id}"
        folder.mkdir(parents=True, exist_ok=True)

        cv_path = folder / "tailored_cv.md"
        cover_letter_path = folder / "cover_letter.md"
        answers_path = folder / "application_answers.md"
        metadata_path = folder / "metadata.json"

        matched_skills = self._matched_skills(profile.skills, job.description)

        cv_path.write_text(self._build_cv(profile, job, matched_skills), encoding="utf-8")
        cover_letter_path.write_text(self._build_cover_letter(profile, job, matched_skills), encoding="utf-8")
        answers_path.write_text(self._build_application_answers(profile, job, matched_skills), encoding="utf-8")
        metadata_path.write_text(
            json.dumps(
                {
                    "job_id": job.id,
                    "title": job.title,
                    "company": job.company,
                    "url": job.url,
                    "matched_skills": matched_skills,
                    "generated_at_utc": datetime.utcnow().isoformat(),
                },
                indent=2,
            ),
            encoding="utf-8",
        )

        return ApplicationArtifact(
            job_id=job.id,
            folder=folder,
            cv_path=cv_path,
            cover_letter_path=cover_letter_path,
            application_answers_path=answers_path,
        )

    @staticmethod
    def _matched_skills(skills: list[str], text: str) -> list[str]:
        haystack = text.lower()
        matches = [skill for skill in skills if skill.lower() in haystack]
        return matches if matches else skills[:5]

    @staticmethod
    def _build_cv(profile: CandidateProfile, job: JobPosting, matched_skills: list[str]) -> str:
        base_cv = ""
        if profile.base_cv_path.exists():
            base_cv = profile.base_cv_path.read_text(encoding="utf-8")
        skills = "\n".join(f"- {skill}" for skill in matched_skills)
        publications = "\n".join(f"- {pub}" for pub in profile.publications)
        achievements = "\n".join(f"- {item}" for item in profile.achievements) or "- Add your top measurable achievements"
        return f"""# {profile.full_name}\n\nEmail: {profile.email}\n\n## Target Role\n{job.title} at {job.company}\n\n## Tailoring Summary\n- Institution: {job.company}\n- Location: {job.location}\n- Role Link: {job.url}\n\n## Matched Skills\n{skills}\n\n## Selected Publications\n{publications}\n\n## Key Achievements\n{achievements}\n\n## Research Summary\n{profile.research_summary}\n\n## Base CV (source material)\n{base_cv}\n"""

    @staticmethod
    def _build_cover_letter(profile: CandidateProfile, job: JobPosting, matched_skills: list[str]) -> str:
        return f"""Dear Hiring Committee,\n\nI am applying for the {job.title} position at {job.company}. My research program in {profile.research_summary} aligns strongly with your role requirements.\n\nFor this position, my strongest matching skills are: {', '.join(matched_skills[:5])}. I would be excited to contribute these strengths while collaborating across your research team.\n\nI have attached a tailored CV and would welcome the opportunity to discuss fit and ongoing projects.\n\nSincerely,\n{profile.full_name}\n{profile.email}\n"""

    @staticmethod
    def _build_application_answers(profile: CandidateProfile, job: JobPosting, matched_skills: list[str]) -> str:
        return f"""# Application Notes — {job.title} ({job.company})\n\n## Why this role?\nThis role aligns with my research focus: {profile.research_summary}.\n\n## Top qualifications to paste into forms\n- {profile.full_name}\n- Email: {profile.email}\n- Skills: {', '.join(matched_skills[:8])}\n\n## 2–3 sentence fit summary\nI am a researcher focused on {profile.research_summary}. My experience in {', '.join(matched_skills[:5])} and peer-reviewed publishing makes me a strong match for this postdoctoral role.\n\n## Submission checklist\n- [ ] Tailored CV uploaded\n- [ ] Cover letter uploaded\n- [ ] Publications list attached\n- [ ] References entered\n- [ ] Application submitted via {job.url}\n"""
