from app.main import app
from fastapi.testclient import TestClient
from pathlib import Path

client = TestClient(app)
file_path = Path('tests/sample_resume.pdf')
with file_path.open('rb') as f:
    files = {'file': ('sample_resume.pdf', f, 'application/pdf')}
    resp = client.post('/api/resumes/upload', files=files)
    print('status', resp.status_code)
    print(resp.json())
