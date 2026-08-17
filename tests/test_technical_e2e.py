from fastapi.testclient import TestClient
from app.main import app


def test_technical_flow():
    with TestClient(app) as client:
        # assume candidate 1 exists from previous tests; if not, upload sample resume
        r = client.post('/api/technical/start', json={'candidate_id': 1})
        assert r.status_code == 200
        data = r.json()
        assert 'problem_id' in data and 'problem' in data
        pid = data['problem_id']
        # submit solution
        r2 = client.post('/api/technical/answer', json={'candidate_id': 1, 'problem_id': pid, 'solution': 'I would design an endpoint with POST /items and validation using Pydantic.'})
        assert r2.status_code == 200
        js = r2.json()
        assert 'scores' in js and 'overall' in js['scores'] or 'overall' in js['scores']
