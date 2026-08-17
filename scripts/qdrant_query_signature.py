from app.core.config import settings
from qdrant_client import QdrantClient
import inspect
c=QdrantClient(url=settings.QDRANT_URL)
print(inspect.signature(c.query_points))
print(c.query_points.__doc__)
