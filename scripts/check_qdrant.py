from app.core.config import settings
import traceback

print('QDRANT_URL=', settings.QDRANT_URL)
try:
    from qdrant_client import QdrantClient
    client = QdrantClient(url=settings.QDRANT_URL)
    cols = client.get_collections()
    print('collections:', cols)
except Exception as e:
    print('ERROR CONNECTING TO QDRANT')
    traceback.print_exc()
