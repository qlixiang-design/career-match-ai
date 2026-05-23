from __future__ import annotations

from collections import Counter

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.models import JobPosting, LearningStep, MatchResult, ResumeProfile, SkillGap


SKILL_WEIGHTS = {
    "Python": 1.25,
    "FastAPI": 1.15,
    "Docker": 1.1,
    "Kubernetes": 1.15,
    "MLOps": 1.25,
    "LLM": 1.2,
    "RAG": 1.2,
    "Vector Search": 1.15,
    "SQL": 1.1,
    "Testing": 1.1,
    "CI/CD": 1.1,
}


class CareerMatcher:
    def __init__(self, jobs: list[JobPosting]) -> None:
        self.jobs = jobs

    def rank(self, profile: ResumeProfile, top_k: int = 5) -> list[MatchResult]:
        if not self.jobs:
            return []

        corpus = [profile.text, *[job_to_document(job) for job in self.jobs]]
        vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), min_df=1)
        matrix = vectorizer.fit_transform(corpus)
        text_scores = cosine_similarity(matrix[0], matrix[1:]).flatten()

        scored = []
        for job, text_score in zip(self.jobs, text_scores, strict=True):
            skill_score, matched, missing = self._skill_overlap(profile.skills, job.skills)
            experience_score = self._experience_fit(profile.years_experience, job.level)
            blended_score = (0.52 * float(text_score)) + (0.36 * skill_score) + (0.12 * experience_score)
            final_score = min(0.98, 0.18 + (0.82 * blended_score))
            scored.append(
                MatchResult(
                    job=job,
                    score=round(final_score * 100, 1),
                    matched_skills=matched,
                    missing_skills=self._build_gaps(missing, job),
                    highlights=self._highlights(profile, job, matched, experience_score),
                )
            )

        return sorted(scored, key=lambda result: result.score, reverse=True)[:top_k]

    def learning_plan(self, matches: list[MatchResult]) -> list[LearningStep]:
        missing_counter: Counter[str] = Counter()
        for result in matches[:3]:
            for gap in result.missing_skills:
                missing_counter[gap.skill] += 2 if gap.priority == "high" else 1

        plan = []
        for skill, _ in missing_counter.most_common(5):
            plan.append(
                LearningStep(
                    title=f"Build confidence in {skill}",
                    focus=learning_focus(skill),
                    resources=resource_suggestions(skill),
                )
            )
        return plan

    def _skill_overlap(self, resume_skills: list[str], job_skills: list[str]) -> tuple[float, list[str], list[str]]:
        resume_lookup = {skill.lower(): skill for skill in resume_skills}
        matched = [skill for skill in job_skills if skill.lower() in resume_lookup]
        missing = [skill for skill in job_skills if skill.lower() not in resume_lookup]

        total_weight = sum(SKILL_WEIGHTS.get(skill, 1.0) for skill in job_skills)
        matched_weight = sum(SKILL_WEIGHTS.get(skill, 1.0) for skill in matched)
        score = matched_weight / total_weight if total_weight else 0.0
        return float(score), matched, missing

    def _experience_fit(self, years: float, level: str) -> float:
        target = 1 if "Entry" in level else 3 if "Mid-Level" in level else 5
        if years <= 0:
            return 0.45
        return float(np.clip(years / target, 0.35, 1.0))

    def _build_gaps(self, missing: list[str], job: JobPosting) -> list[SkillGap]:
        priority_skills = set(job.skills[:4])
        gaps = []
        for skill in missing:
            priority = "high" if skill in priority_skills or SKILL_WEIGHTS.get(skill, 1.0) >= 1.15 else "medium"
            gaps.append(
                SkillGap(
                    skill=skill,
                    priority=priority,
                    reason=f"{skill} appears in the target requirements for {job.title}.",
                )
            )
        return gaps

    def _highlights(
        self,
        profile: ResumeProfile,
        job: JobPosting,
        matched: list[str],
        experience_score: float,
    ) -> list[str]:
        highlights = []
        if matched:
            highlights.append(f"Strong overlap on {', '.join(matched[:4])}.")
        if experience_score >= 0.85:
            highlights.append(f"Experience level aligns with {job.level} expectations.")
        if profile.headline and profile.headline.lower().split()[0] in job.description.lower():
            highlights.append("Resume headline is semantically close to the role.")
        return highlights or ["Relevant keywords appear in the resume and job description."]


def job_to_document(job: JobPosting) -> str:
    return " ".join(
        [
            job.title,
            job.company,
            job.level,
            " ".join(job.skills),
            " ".join(job.responsibilities),
            job.description,
        ]
    )


def learning_focus(skill: str) -> str:
    focus_by_skill = {
        "Docker": "Package this app, add health checks, and explain image layers in the README.",
        "FastAPI": "Add authentication, validation, and OpenAPI examples to a production API.",
        "MLOps": "Track model inputs, outputs, latency, and drift metrics for a deployed service.",
        "Kubernetes": "Deploy the service locally with kind and document rollout commands.",
        "LLM": "Build an evaluation set and compare prompt variants with measurable criteria.",
        "RAG": "Index documents, retrieve citations, and evaluate answer groundedness.",
        "Vector Search": "Experiment with embeddings and nearest-neighbor retrieval quality.",
        "SQL": "Model job applications and analytics tables with realistic queries.",
        "Testing": "Write API, unit, and regression tests for edge cases.",
        "CI/CD": "Automate linting, testing, image builds, and deployment checks.",
    }
    return focus_by_skill.get(skill, f"Build a small feature that uses {skill} in a realistic workflow.")


def resource_suggestions(skill: str) -> list[str]:
    return [
        f"Create a portfolio issue titled 'Improve {skill} depth'",
        f"Ship one commit that demonstrates {skill} hands-on",
        f"Write a short README note explaining design tradeoffs around {skill}",
    ]
