from fastapi.testclient import TestClient
from app.main import app


def test_assessment_endpoint():
    with TestClient(app) as client:
        r = client.get('/api/assessment/1')
        assert r.status_code == 200
        js = r.json()
        assert 'final_score' in js and 'level' in js
