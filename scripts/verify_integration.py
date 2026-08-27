"""Verify configured database, real Qdrant, embeddings, and a RAG round trip.

Run this with the Docker/production configuration (VECTOR_STORE_PROVIDER=qdrant).
It deliberately fails for the offline in-memory test configuration.
"""
from uuid import uuid4
from pathlib import Path
import sys

from sqlalchemy import inspect

# Allow the documented `python scripts/verify_integration.py` invocation.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.core.config import settings
from app.db.database import engine
from app.rag.embeddings import embed_text
from app.rag.qdrant_client import QdrantService


def main() -> None:
    if settings.VECTOR_STORE_PROVIDER.lower() != "qdrant":
        raise SystemExit("Integration verification requires VECTOR_STORE_PROVIDER=qdrant")

    with engine.connect() as connection:
        connection.exec_driver_sql("SELECT 1")
    print("Database: CONNECTED")
    print("Tables:", ", ".join(inspect(engine).get_table_names()))

    store = QdrantService()
    store.create_collection(settings.EMBEDDING_DIMENSION)
    print("Qdrant: CONNECTED")

    vector = embed_text("Phase 1 integration verification for Python and FastAPI")
    if len(vector) != settings.EMBEDDING_DIMENSION:
        raise RuntimeError("Embedding dimension does not match configuration")
    print(f"Embedding provider: WORKING ({settings.EMBEDDING_PROVIDER}, {len(vector)} dimensions)")

    candidate_id = -999_999
    point_id = int(uuid4().int % 2_000_000_000)
    payload = {"candidate_id": candidate_id, "source_type": "verification", "source_id": str(point_id), "section": "verification", "text": "Python FastAPI integration verification"}
    try:
        store.upsert_resume_chunks([{"id": point_id, "vector": vector, "payload": payload}])
        matches = store.search_similar(vector, top_k=1, filter={"must": [{"key": "candidate_id", "match": {"value": candidate_id}}]})
        if not matches or matches[0].payload.get("source_id") != str(point_id):
            raise RuntimeError("RAG round trip returned no matching vector")
        print("RAG: WORKING")
    finally:
        store.delete_candidate_vectors(candidate_id)

    print("Assessment: covered by pytest Phase 1 flow")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        raise SystemExit(f"Integration verification failed: {exc}") from None
