# AI-Driven Resume Assessment System

Minimal implementation scaffold for the internship project. See `.env.example` for required variables.

Run locally with Docker:

```bash
docker compose up -d
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Swagger: http://localhost:8000/docs

Dev: quick lightweight Docker (no heavy ML deps)

```bash
# from project root
docker compose -f docker-compose.dev.yml up --build
# then open http://localhost:8000/ui/
```
