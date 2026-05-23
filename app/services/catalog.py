from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from app.models import JobPosting


DATA_DIR = Path(__file__).resolve().parent.parent / "data"
JOBS_FILE = DATA_DIR / "jobs.json"


@lru_cache(maxsize=1)
def load_jobs() -> list[JobPosting]:
    with JOBS_FILE.open("r", encoding="utf-8") as file:
        raw_jobs = json.load(file)
    return [JobPosting.model_validate(item) for item in raw_jobs]


@lru_cache(maxsize=1)
def known_skills() -> list[str]:
    skills: set[str] = set()
    for job in load_jobs():
        skills.update(job.skills)
    skills.update(
        {
            "Airflow",
            "AWS",
            "Azure",
            "Django",
            "Flask",
            "Git",
            "GraphQL",
            "HTML",
            "Java",
            "JavaScript",
            "Linux",
            "Machine Learning",
            "MongoDB",
            "NLP",
            "Pandas",
            "PyTorch",
            "React",
            "Spark",
            "TensorFlow",
            "TypeScript",
        }
    )
    return sorted(skills, key=str.lower)
