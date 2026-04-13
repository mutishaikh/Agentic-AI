from __future__ import annotations

import os
from datetime import datetime

import httpx

from .models import JobPosting


class LinkedInJobSource:
    """Collects LinkedIn job postings via a configurable external provider API.

    Notes:
    - Direct scraping of LinkedIn can violate terms and break frequently.
    - This class expects an API proxy/provider compatible with RapidAPI style payload.
    """

    def __init__(self) -> None:
        self.api_host = os.getenv("LINKEDIN_API_HOST", "linkedin-data-api.p.rapidapi.com")
        self.api_key = os.getenv("LINKEDIN_API_KEY")

    def search_postdoc_jobs(
        self,
        keywords: str,
        location: str = "United States",
        limit: int = 25,
    ) -> list[JobPosting]:
        if not self.api_key:
            return self._mock_results(keywords, location)

        params = {
            "keywords": keywords,
            "location": location,
            "datePosted": "past-24h",
            "sort": "mostRecent",
        }
        headers = {
            "x-rapidapi-key": self.api_key,
            "x-rapidapi-host": self.api_host,
        }

        with httpx.Client(timeout=30) as client:
            response = client.get(
                f"https://{self.api_host}/search-jobs-v2",
                params=params,
                headers=headers,
            )
            response.raise_for_status()
            payload = response.json()

        postings: list[JobPosting] = []
        for item in payload.get("data", [])[:limit]:
            posted_at = None
            if posted_ts := item.get("postedDateTimestamp"):
                posted_at = datetime.fromtimestamp(posted_ts / 1000)
            postings.append(
                JobPosting(
                    id=str(item.get("jobId") or item.get("id") or item.get("title")),
                    title=item.get("title", "Unknown title"),
                    company=item.get("company", "Unknown company"),
                    location=item.get("location", location),
                    url=item.get("jobUrl", ""),
                    description=item.get("description", ""),
                    posted_at=posted_at,
                )
            )
        return postings

    @staticmethod
    def _mock_results(keywords: str, location: str) -> list[JobPosting]:
        now = datetime.utcnow()
        return [
            JobPosting(
                id="mock-001",
                title=f"Postdoctoral Researcher ({keywords})",
                company="Example University",
                location=location,
                url="https://www.linkedin.com/jobs/view/mock-001",
                description="Research position focused on AI for healthcare and publications.",
                posted_at=now,
            )
        ]
