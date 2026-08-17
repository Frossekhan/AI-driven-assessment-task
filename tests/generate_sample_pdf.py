import fitz

doc = fitz.open()
page = doc.new_page()
text = """
John Doe
Email: john.doe@example.com
Phone: +1 555 123 4567

Summary
Experienced Python developer with FastAPI and PostgreSQL experience.

Skills
Python, FastAPI, PostgreSQL, Docker

Experience
Company A - Backend Developer
Worked on building REST APIs using FastAPI.

Education
BSc Computer Science
"""
page.insert_text((72,72), text)
doc.save('tests/sample_resume.pdf')
print('sample resume saved to tests/sample_resume.pdf')
