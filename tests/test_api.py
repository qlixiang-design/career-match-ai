from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_jobs_endpoint_returns_catalog() -> None:
    response = client.get("/api/jobs")
    assert response.status_code == 200
    assert len(response.json()) >= 3


def test_match_endpoint_returns_ranked_jobs() -> None:
    response = client.post(
        "/api/match",
        json={
            "resume_text": "Alex\nBackend Engineer\n4 years experience with Python, FastAPI, SQL, Docker, Testing and GitHub Actions.",
            "top_k": 3,
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["profile"]["name"] == "Alex"
    assert len(payload["matches"]) == 3
    assert payload["matches"][0]["score"] >= payload["matches"][-1]["score"]
