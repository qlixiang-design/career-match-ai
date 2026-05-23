from __future__ import annotations

import re

from app.models import ResumeProfile
from app.services.catalog import known_skills


YEAR_PATTERNS = [
    re.compile(r"(\d+(?:\.\d+)?)\+?\s*(?:years|yrs)\s+(?:of\s+)?experience", re.IGNORECASE),
    re.compile(r"experience\s*[:\-]\s*(\d+(?:\.\d+)?)\+?\s*(?:years|yrs)", re.IGNORECASE),
]


def parse_resume(text: str) -> ResumeProfile:
    cleaned = normalize_text(text)
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    name = lines[0][:80] if lines else "Candidate"
    headline = lines[1][:120] if len(lines) > 1 else infer_headline(cleaned)

    return ResumeProfile(
        name=name,
        headline=headline,
        years_experience=extract_years(cleaned),
        skills=extract_skills(cleaned),
        text=cleaned,
    )


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def extract_years(text: str) -> float:
    for pattern in YEAR_PATTERNS:
        match = pattern.search(text)
        if match:
            return float(match.group(1))
    return 0.0


def extract_skills(text: str) -> list[str]:
    lowered = text.lower()
    found = []
    for skill in known_skills():
        if re.search(rf"(?<![a-z0-9+#]){re.escape(skill.lower())}(?![a-z0-9+#])", lowered):
            found.append(skill)
    return found


def infer_headline(text: str) -> str:
    lowered = text.lower()
    if "machine learning" in lowered or "mlops" in lowered:
        return "Machine learning engineer"
    if "analytics" in lowered or "experiment" in lowered:
        return "Data analyst"
    if "fastapi" in lowered or "backend" in lowered:
        return "Backend engineer"
    return "Software engineer"
