from app.models import JobPosting
from app.services.matcher import CareerMatcher
from app.services.resume_parser import parse_resume


def test_rank_prefers_role_with_matching_skills() -> None:
    jobs = [
        JobPosting(
            id="backend",
            title="Backend Engineer",
            company="A",
            location="Remote",
            level="Mid-Level",
            salary_range="$1-$2",
            skills=["Python", "FastAPI", "Docker", "Testing"],
            responsibilities=["Build APIs"],
            description="Python FastAPI backend APIs with Docker and tests.",
        ),
        JobPosting(
            id="analyst",
            title="Analyst",
            company="B",
            location="Remote",
            level="Mid-Level",
            salary_range="$1-$2",
            skills=["SQL", "Tableau", "Statistics"],
            responsibilities=["Analyze funnels"],
            description="Product analytics, dashboards, and statistics.",
        ),
    ]
    profile = parse_resume("Alex\nBackend Engineer\n3 years experience with Python, FastAPI, Docker and Testing.")
    results = CareerMatcher(jobs).rank(profile, top_k=2)
    assert results[0].job.id == "backend"
    assert results[0].score > results[1].score


def test_learning_plan_uses_missing_skills() -> None:
    profile = parse_resume("Alex\nEngineer\n3 years experience with Python and FastAPI.")
    results = CareerMatcher(
        [
            JobPosting(
                id="ml",
                title="ML Platform Engineer",
                company="A",
                location="Remote",
                level="Mid-Senior",
                salary_range="$1-$2",
                skills=["Python", "FastAPI", "Docker", "Kubernetes", "MLOps"],
                responsibilities=["Deploy models"],
                description="Python FastAPI Docker Kubernetes MLOps",
            )
        ]
    ).rank(profile)
    plan = CareerMatcher([]).learning_plan(results)
    assert any("Docker" in step.title for step in plan)
