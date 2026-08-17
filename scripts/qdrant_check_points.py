from app.core.config import settings
from qdrant_client import QdrantClient

c=QdrantClient(url=settings.QDRANT_URL)
res = c.query_points(collection_name=settings.QDRANT_COLLECTION_NAME, query=[0.0]*384, limit=10)
print('sample query result count', len(res.points))
for p in res.points:
    print('p', p)
