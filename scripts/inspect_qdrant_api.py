from app.core.config import settings
from qdrant_client import QdrantClient
c=QdrantClient(url=settings.QDRANT_URL)
print([m for m in dir(c) if not m.startswith('_')])
