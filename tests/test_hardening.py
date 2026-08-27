import io
import os
import time

from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.security import create_access_token
from app.main import app
from app.rag.embeddings import DeterministicTestEmbeddingProvider
from app.rag.qdrant_client import InMemoryVectorStore


def headers(client, suffix):
    response = client.post("/api/auth/register", json={"email": f"hardening_{suffix}_{time.time_ns()}@example.com", "password": "secure-password"})
    assert response.status_code == 201
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_embeddings_are_deterministic_and_dimension_checked():
    provider = DeterministicTestEmbeddingProvider(32)
    first = provider.embed_documents(["same input"])[0]
    second = provider.embed_documents(["same input"])[0]
    assert first == second
    assert len(first) == 32


def test_memory_rag_is_candidate_scoped():
    original_provider = settings.VECTOR_STORE_PROVIDER
    original_dimension = settings.EMBEDDING_DIMENSION
    original_collection = settings.QDRANT_COLLECTION_NAME
    try:
        settings.VECTOR_STORE_PROVIDER = "memory"
        settings.QDRANT_COLLECTION_NAME = "hardening_isolation"
        store = InMemoryVectorStore()
        vector = [1] + [0] * (original_dimension - 1)
        store.upsert_resume_chunks([
            {"id": 10001, "vector": vector, "payload": {"candidate_id": 1, "source_type": "resume", "text": "A"}},
            {"id": 10002, "vector": vector, "payload": {"candidate_id": 2, "source_type": "resume", "text": "B"}},
        ])
        results = store.search_similar(vector, filter={"must": [{"key": "candidate_id", "match": {"value": 1}}]})
        assert [item.payload["candidate_id"] for item in results] == [1]
    finally:
        settings.VECTOR_STORE_PROVIDER = original_provider
        settings.EMBEDDING_DIMENSION = original_dimension
        settings.QDRANT_COLLECTION_NAME = original_collection


def test_invalid_token_and_malformed_upload_are_rejected():
    with TestClient(app) as client:
        assert client.get("/api/candidate/profile", headers={"Authorization": "Bearer invalid"}).status_code == 401
        malformed = client.post("/api/resumes/upload", files={"file": ("resume.txt", io.BytesIO(b"not a pdf"), "text/plain")})
        assert malformed.status_code == 400


def test_assessment_start_resumes_open_question():
    with TestClient(app) as client:
        auth = headers(client, "resume")
        client.put("/api/candidate/profile", headers=auth, json={
            "location": "Remote", "phone": "1234567890", "skills": ["Python", "FastAPI", "PostgreSQL"],
            "education": [{"degree": "BSc", "institution": "University", "specialization": "Computer Science", "graduation_year": 2022}],
            "experience": [{"company": "Company", "role": "Engineer", "duration": "2 years", "responsibilities": "Built APIs and tests"}],
            "projects": [{"name": "Project", "purpose": "Serve users", "contribution": "Built backend", "technologies": "Python", "outcome": "Improved speed"}],
            "career_preferences": {"desired_roles": ["Python Backend Developer"], "domains": ["Software"], "work_preferences": {"mode": "remote"}},
        })
        recommendations = client.post("/api/candidate/roles/recommend", headers=auth)
        assert recommendations.status_code == 200
        role = recommendations.json()[0]["role"]
        assert client.post("/api/candidate/roles/select", headers=auth, json={"roles": [role, "FastAPI Backend Developer"]}).status_code == 200
        first = client.post("/api/candidate/assessment/start", headers=auth).json()
        second = client.post("/api/candidate/assessment/start", headers=auth).json()
        assert first["question_id"] == second["question_id"]
        assert second["resumed"] is True
