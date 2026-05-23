from __future__ import annotations

from pydantic import BaseModel, Field


class JobPosting(BaseModel):
    id: str
    title: str
    company: str
    location: str
    level: str
    salary_range: str
    skills: list[str]
    responsibilities: list[str]
    description: str


class ResumeProfile(BaseModel):
    name: str = "Candidate"
    headline: str = ""
    years_experience: float = 0
    skills: list[str] = Field(default_factory=list)
    text: str


class SkillGap(BaseModel):
    skill: str
    priority: str
    reason: str


class LearningStep(BaseModel):
    title: str
    focus: str
    resources: list[str]


class MatchResult(BaseModel):
    job: JobPosting
    score: float
    matched_skills: list[str]
    missing_skills: list[SkillGap]
    highlights: list[str]


class MatchRequest(BaseModel):
    resume_text: str = Field(min_length=20)
    top_k: int = Field(default=5, ge=1, le=10)


class MatchResponse(BaseModel):
    profile: ResumeProfile
    matches: list[MatchResult]
    learning_plan: list[LearningStep]
