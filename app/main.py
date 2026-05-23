from __future__ import annotations

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.models import JobPosting, MatchRequest, MatchResponse
from app.services.catalog import load_jobs
from app.services.matcher import CareerMatcher
from app.services.resume_parser import parse_resume


app = FastAPI(
    title="CareerMatch AI",
    description="Resume-to-job matching API with skill-gap analysis and learning plans.",
    version="1.0.0",
)
app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.get("/", include_in_schema=False)
def index() -> FileResponse:
    return FileResponse("app/static/index.html")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/jobs", response_model=list[JobPosting])
def list_jobs() -> list[JobPosting]:
    return load_jobs()


@app.post("/api/match", response_model=MatchResponse)
def match_resume(payload: MatchRequest) -> MatchResponse:
    profile = parse_resume(payload.resume_text)
    matcher = CareerMatcher(load_jobs())
    matches = matcher.rank(profile, payload.top_k)
    return MatchResponse(
        profile=profile,
        matches=matches,
        learning_plan=matcher.learning_plan(matches),
    )
