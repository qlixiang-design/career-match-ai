# CareerMatch AI

CareerMatch AI is a portfolio-grade FastAPI application that ranks job postings against a resume, explains skill gaps, and generates a focused learning plan.

The project is designed for job-search demos: it has an API, a browser dashboard, tests, Docker support, CI, and a clean service-oriented code structure.

## Highlights

- Resume parsing for name, headline, experience, and known skills
- TF-IDF semantic matching with skill-overlap and experience-fit scoring
- Explainable match cards with matched skills, missing skills, and reasoning
- Learning plan generated from the highest-impact missing skills
- FastAPI backend with interactive OpenAPI docs
- Plain JavaScript dashboard served by the API
- Unit/API tests, Ruff linting, Dockerfile, and GitHub Actions CI

## Tech Stack

- Python 3.12
- FastAPI
- scikit-learn
- Pydantic
- Vanilla JavaScript, HTML, CSS
- Pytest, Ruff
- Docker

## Architecture

```text
app/
  main.py                  FastAPI routes and static dashboard
  models.py                Pydantic request/response/domain models
  data/jobs.json           Curated sample job catalog
  services/
    catalog.py             Job catalog and known-skill loading
    resume_parser.py       Resume normalization, skill extraction, experience parsing
    matcher.py             TF-IDF ranking, skill-gap analysis, learning-plan generation
  static/
    index.html             Dashboard UI
    app.js                 Client-side API integration
    styles.css             Responsive dashboard styling
tests/
  test_api.py
  test_matcher.py
  test_resume_parser.py
```

## Quick Start

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Open:

- Dashboard: http://127.0.0.1:8000
- API docs: http://127.0.0.1:8000/docs

## Run Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m ruff check app tests
```

## Docker

```powershell
docker build -t career-match-ai .
docker run --rm -p 8000:8000 career-match-ai
```

## API Example

```bash
curl -X POST http://127.0.0.1:8000/api/match \
  -H "Content-Type: application/json" \
  -d '{"resume_text":"Alex\nBackend Engineer\n4 years experience with Python, FastAPI, Docker and SQL.","top_k":3}'
```

## Why This Project Matters

This project demonstrates production-oriented backend skills and applied machine-learning thinking without requiring external APIs. It shows how to design explainable scoring, expose typed API contracts, write automated tests, package an app for deployment, and present the result through a polished dashboard.
