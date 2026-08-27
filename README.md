# AI Candidate Intelligence and Job Readiness Platform

Phase 1 candidate workflow: registration/login, resume parsing, structured profile, candidate-isolated RAG, completeness and gap filling, role recommendations, role selection, adaptive assessment, benchmarking, and readiness reporting.

## Setup

Create a virtual environment and install dependencies:

```bash
python -m venv .venv
.venv\\Scripts\\activate  # Windows PowerShell
pip install -r requirements.txt
copy .env.example .env
```

Run PostgreSQL and Qdrant locally with Docker:

```bash
docker compose up -d postgres qdrant
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Swagger: http://localhost:8000/docs

## Architecture

- FastAPI exposes the REST API and Swagger documentation.
- PostgreSQL is the authoritative source for candidates, profiles, evidence, questions, answers, and benchmarks.
- Qdrant stores searchable resume/profile chunks only; every vector is filtered by `candidate_id`.
- The LLM boundary in `app/llm/client.py` supports OpenAI-compatible providers with timeout, retries, JSON parsing, and Pydantic validation.
- Set `LLM_PROVIDER=mock` for local deterministic fallback behavior. Set `LLM_PROVIDER=openai`, `LLM_MODEL`, `LLM_API_KEY`, and `LLM_BASE_URL` for production AI evaluation.

## Candidate APIs

Authenticate with `/api/auth/register` or `/api/auth/login`, then send `Authorization: Bearer <token>` to candidate endpoints:

```text
GET/PUT /api/candidate/profile
GET     /api/candidate/completeness
POST    /api/candidate/gaps/start
POST    /api/candidate/gaps/answer
GET     /api/candidate/gaps/status
POST    /api/candidate/roles/recommend
POST    /api/candidate/roles/select
POST    /api/candidate/assessment/start
POST    /api/candidate/assessment/answer
GET     /api/candidate/assessment/history
GET     /api/candidate/benchmark/{role}
GET     /api/candidate/readiness/{role}
```

Role recommendations require the configured `PROFILE_COMPLETENESS_THRESHOLD` (70 by default). Thresholds, assessment limits, benchmark weights, database URL, Qdrant URL, and LLM credentials are configured through `.env`; see `.env.example`.

## Vector stores and embeddings

Production/Docker uses `VECTOR_STORE_PROVIDER=qdrant` with `EMBEDDING_PROVIDER=real`. Qdrant runs at `QDRANT_URL`; the application creates the configured collection and rejects a collection whose vector size differs from `EMBEDDING_DIMENSION`. Real embeddings use the configured SentenceTransformers model. Set `EMBEDDING_ALLOW_DOWNLOADS=true` only where model downloads are permitted, or pre-populate the model cache.

For offline development and all ordinary pytest runs, use `VECTOR_STORE_PROVIDER=memory` and `EMBEDDING_PROVIDER=test`. The deterministic provider makes no network requests, always returns `EMBEDDING_DIMENSION` values, and the in-memory vector store performs real local upsert/search behavior. This is deliberately separate from Qdrant integration verification.

## Testing

```bash
python -m compileall -q app
python -m pytest --collect-only -q
python -m pytest -q
```

Unit and endpoint tests need no Docker services with the offline providers. The real integration check requires PostgreSQL, Qdrant, `VECTOR_STORE_PROVIDER=qdrant`, and an available real embedding model:

```bash
docker compose up -d postgres qdrant
python scripts/verify_integration.py
```

`verify_integration.py` verifies database access, the Qdrant collection, embedding dimensionality, and a Qdrant write/query/delete RAG round trip. It intentionally fails if configured to use the in-memory test store.

Dev: quick lightweight Docker (no heavy ML deps)

```bash
# from project root
docker compose -f docker-compose.dev.yml up --build
# then open http://localhost:8000/ui/
```
