from fastapi.testclient import TestClient
from app.main import app
from pprint import pprint

client = TestClient(app)

# Interview start
resp = client.post('/api/interview/start', json={'candidate_id': 1})
print('Interview start status', resp.status_code)
print(resp.json())
q = resp.json().get('question_id')
# Answer
resp2 = client.post('/api/interview/answer', json={'candidate_id': 1, 'question_id': q, 'answer': 'I used Python and FastAPI to build backend services exposing REST APIs.'})
print('Interview answer status', resp2.status_code)
pprint(resp2.json())

# Technical start
r = client.post('/api/technical/start', json={'candidate_id': 1})
print('Tech start', r.status_code)
print(r.json())
pid = r.json().get('problem_id')
# Technical answer
ra = client.post('/api/technical/answer', json={'candidate_id':1, 'problem_id': pid, 'solution': 'I would define Pydantic models, use APIRouter, and add validation via dependencies.'})
print('Tech answer', ra.status_code)
print(ra.json())

# Final assessment
rf = client.get('/api/assessment/1')
print('Final assessment', rf.status_code)
pprint(rf.json())
