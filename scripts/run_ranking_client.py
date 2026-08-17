from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
resp = client.post('/api/ranking/', json={'job_description': 'Looking for a Python backend engineer with FastAPI and PostgreSQL experience.'})
print('ranking status', resp.status_code)
print(resp.json())
