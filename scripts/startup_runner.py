"""Startup runner: run DB create_all and ensure Qdrant collection. Intended for Docker entrypoint.
"""
from app.core.config import settings
from app.db.database import ensure_additive_schema

if __name__ == '__main__':
    print('Running startup: create/update DB tables additively')
    ensure_additive_schema()
    try:
        from app.rag.qdrant_client import QdrantService
        qs = QdrantService()
        qs.create_collection(vector_size=settings.EMBEDDING_DIMENSION)
        print('Qdrant collection ensured')
    except Exception as e:
        print('Qdrant ensure failed:', e)
