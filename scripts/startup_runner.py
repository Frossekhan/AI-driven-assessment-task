"""Startup runner: run DB create_all and ensure Qdrant collection. Intended for Docker entrypoint.
"""
from app.db.database import Base, engine

if __name__ == '__main__':
    print('Running startup: create DB tables')
    Base.metadata.create_all(bind=engine)
    try:
        from app.rag.qdrant_client import QdrantService
        qs = QdrantService()
        qs.create_collection(vector_size=384)
        print('Qdrant collection ensured')
    except Exception as e:
        print('Qdrant ensure failed:', e)
