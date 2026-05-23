from app.services.resume_parser import extract_skills, extract_years, parse_resume


def test_extract_years_from_resume_text() -> None:
    assert extract_years("I have 4 years experience building APIs.") == 4
    assert extract_years("Experience: 2.5 yrs in analytics") == 2.5


def test_extract_skills_uses_known_catalog_terms() -> None:
    skills = extract_skills("Python, FastAPI, Docker, SQL and GitHub Actions")
    assert "Python" in skills
    assert "FastAPI" in skills
    assert "Docker" in skills


def test_parse_resume_builds_profile() -> None:
    profile = parse_resume(
        """
        Alex Chen
        Backend Engineer
        4 years experience with Python, FastAPI, Docker and SQL.
        """
    )
    assert profile.name == "Alex Chen"
    assert profile.headline == "Backend Engineer"
    assert profile.years_experience == 4
    assert "Python" in profile.skills
