import time

from fastapi.testclient import TestClient

from app.main import app


def register(client, suffix):
    response = client.post("/api/auth/register", json={"email": f"phase1_{suffix}_{time.time_ns()}@example.com", "password": "strong-password", "name": "Candidate"})
    assert response.status_code == 201
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def complete_profile(client, headers):
    response = client.put("/api/candidate/profile", headers=headers, json={
        "name": "Candidate", "phone": "+1 555 111 2222", "location": "Remote",
        "skills": ["Python", "FastAPI", "PostgreSQL", "Docker"],
        "education": [{"degree": "BSc", "institution": "Example University", "specialization": "Computer Science", "graduation_year": 2024}],
        "experience": [{"company": "Example Co", "role": "Backend Engineer", "duration": "2 years", "responsibilities": "Built and tested REST APIs"}],
        "projects": [{"name": "API Platform", "purpose": "Serve customer data", "contribution": "Designed backend services", "technologies": "Python, FastAPI", "outcome": "Reduced response time"}],
        "career_preferences": {"desired_roles": ["Python Backend Developer", "FastAPI Backend Developer"], "domains": ["Software"], "work_preferences": {"mode": "remote"}},
    })
    assert response.status_code == 200


def test_authentication_and_candidate_isolation():
    with TestClient(app) as client:
        headers_a = register(client, "a")
        headers_b = register(client, "b")
        assert client.get("/api/candidate/profile").status_code == 401
        assert client.get("/api/candidate/profile", headers=headers_a).status_code == 200
        assert client.post("/api/candidate/gaps/answer", headers=headers_a, json={"question_id": 999999, "answer": "private"}).status_code == 404
        assert client.get("/api/candidate/profile", headers=headers_b).json()["candidate"]["email"] != client.get("/api/candidate/profile", headers=headers_a).json()["candidate"]["email"]


def test_phase1_profile_threshold_and_adaptive_assessment():
    with TestClient(app) as client:
        headers = register(client, "flow")
        assert client.post("/api/candidate/roles/recommend", headers=headers).status_code == 409
        complete_profile(client, headers)
        recommendations = client.post("/api/candidate/roles/recommend", headers=headers).json()
        assert 2 <= len(recommendations) <= 5
        roles = [item["role"] for item in recommendations[:2]]
        assert client.post("/api/candidate/roles/select", headers=headers, json={"roles": roles}).status_code == 200
        question = client.post("/api/candidate/assessment/start", headers=headers).json()
        for _ in range(6):
            result = client.post("/api/candidate/assessment/answer", headers=headers, json={"question_id": question["question_id"], "answer": "I would implement validation, tests, monitoring, and clear failure handling for this competency."}).json()
            if result["complete"]:
                break
            question = {"question_id": result["next_question_id"]}
        report = client.get(f"/api/candidate/readiness/{roles[0]}", headers=headers)
        assert report.status_code == 200
        assert "improvement_areas" in report.json()
