from fastapi.testclient import TestClient
from app.main import app


def test_interview_flow():
    with TestClient(app) as client:
        # upload resume
        with open('tests/sample_resume.pdf', 'rb') as f:
            files = {'file': ('sample_resume.pdf', f, 'application/pdf')}
            r = client.post('/api/resumes/upload', files=files)
        assert r.status_code == 200
        data = r.json()
        candidate_id = data['structured'].get('candidate_id') if isinstance(data.get('structured'), dict) else None
        # our upload creates a candidate and returns resume_id; candidate_id is in DB; fetch from resume endpoint
        resume_id = data['resume_id']
        # start interview
        r2 = client.post('/api/interview/start', json={'candidate_id': 1})
        assert r2.status_code == 200
        js = r2.json()
        assert 'question_id' in js and 'question' in js
        qid = js['question_id']
        # answer the question
        r3 = client.post('/api/interview/answer', json={'candidate_id': 1, 'question_id': qid, 'answer': 'I used FastAPI to build REST APIs for our service.'})
        assert r3.status_code == 200
        res = r3.json()
        assert 'next_question_id' in res and 'next_question' in res
