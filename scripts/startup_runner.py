"""Startup runner: run DB create_all and ensure Qdrant collection. Intended for Docker entrypoint.
"""
from app.db.database import Base, engine

if __name__ == '__main__':
    print('Running startup: create DB tables')
    # Prefer Alembic migrations if available
    try:
        import subprocess
        print('Attempting to run Alembic migrations')
        subprocess.check_call(["python", "-m", "alembic", "upgrade", "head"]) 
    except Exception as e:
        print('Alembic upgrade failed or not available, falling back to create_all:', e)
        Base.metadata.create_all(bind=engine)
    try:
        from app.rag.qdrant_client import QdrantService
        qs = QdrantService()
        qs.create_collection(vector_size=384)
        print('Qdrant collection ensured')
    except Exception as e:
        print('Qdrant ensure failed:', e)
