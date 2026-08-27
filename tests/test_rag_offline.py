from app.core.config import settings
from app.rag.embeddings import embed_text
from app.rag.qdrant_client import QdrantService


def test_deterministic_embeddings_and_candidate_scoped_memory_retrieval():
    assert settings.EMBEDDING_PROVIDER.lower() in {"test", "deterministic", "memory"}
    assert settings.VECTOR_STORE_PROVIDER.lower() in {"memory", "test", "in-memory"}
    first = embed_text("Python FastAPI resume evidence")
    assert first == embed_text("Python FastAPI resume evidence")
    assert len(first) == settings.EMBEDDING_DIMENSION

    store = QdrantService()
    store.create_collection(settings.EMBEDDING_DIMENSION)
    store.upsert_resume_chunks([
        {"id": 9_001, "vector": first, "payload": {"candidate_id": 9001, "text": "candidate A", "section": "skills"}},
        {"id": 9_002, "vector": first, "payload": {"candidate_id": 9002, "text": "candidate B", "section": "skills"}},
    ])
    results = store.search_similar(first, filter={"must": [{"key": "candidate_id", "match": {"value": 9001}}]})
    assert [result.payload["candidate_id"] for result in results] == [9001]
    store.delete_candidate_vectors(9001)
    store.delete_candidate_vectors(9002)
