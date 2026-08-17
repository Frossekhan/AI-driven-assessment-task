from app.core.config import settings
from qdrant_client import QdrantClient
c=QdrantClient(url=settings.QDRANT_URL)
print([m for m in dir(c) if 'search' in m.lower() or 'upsert' in m.lower() or 'point' in m.lower() or 'collection' in m.lower()])
