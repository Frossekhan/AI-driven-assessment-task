import fitz
from pathlib import Path
from fastapi.testclient import TestClient
from app.main import app
from app.db.session import SessionLocal
from app.models.candidate import Candidate

# create second sample PDF
text = '''Jane Smith
Email: jane.smith@example.com
Phone: +1 555 987 6543

Summary
Senior Data Engineer with Python and AWS experience.

Skills
Python, AWS, Spark, SQL

Experience
Company B - Data Engineer
Built ETL pipelines and data warehouses using Spark and AWS.

Education
MSc Data Engineering
'''

doc = fitz.open()
page = doc.new_page()
page.insert_text((72,72), text)
path = Path('tests/sample_resume_2.pdf')
doc.save(str(path))
print('saved', path)

# upload via TestClient
client = TestClient(app)
with path.open('rb') as f:
    files = {'file': ('sample_resume_2.pdf', f, 'application/pdf')}
    resp = client.post('/api/resumes/upload', files=files)
    print('upload status', resp.status_code, resp.json())
    # get resume id
    rid = resp.json().get('resume_id')

# set candidate name for new candidate
# resumes/upload creates a new candidate with name None; update name for clarity
# find candidate id
if rid:
    db = SessionLocal()
    try:
        from app.models.resume import Resume
        r = db.query(Resume).filter(Resume.id==rid).first()
        if r:
            cand = db.query(Candidate).filter(Candidate.id==r.candidate_id).first()
            if cand:
                cand.name = 'Jane Smith'
                db.add(cand)
                db.commit()
                print('Updated candidate name', cand.id)
    finally:
        db.close()
