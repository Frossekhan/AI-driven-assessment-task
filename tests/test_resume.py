import io
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_upload_invalid():
    r = client.post('/api/resumes/upload', files={'file': ('test.txt', io.BytesIO(b'hello'))})
    assert r.status_code == 400

# Note: testing upload of a real PDF requires a file; skip heavy parsing in CI
