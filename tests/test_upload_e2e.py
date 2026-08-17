import io
from fastapi.testclient import TestClient
from app.main import app


def test_upload_and_parse_sample_pdf():
    with TestClient(app) as client:
        with open('tests/sample_resume.pdf', 'rb') as f:
            files = {'file': ('sample_resume.pdf', f, 'application/pdf')}
            r = client.post('/api/resumes/upload', files=files)
    assert r.status_code == 200
    data = r.json()
    assert 'resume_id' in data
    assert data['status'] == 'parsed'
    assert data['text_length'] > 0
