from fastapi.testclient import TestClient
from app.main import app


def test_ranking_endpoint():
    with TestClient(app) as client:
        r = client.post('/api/ranking', json={'job_description': 'Looking for Python FastAPI developer experienced with REST APIs.'})
        assert r.status_code == 200
        js = r.json()
        assert isinstance(js, list)
