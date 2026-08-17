from app.core.config import settings
from qdrant_client import QdrantClient
from qdrant_client.http import models as rest
import traceback

print('QDRANT_URL=', settings.QDRANT_URL)
try:
    client = QdrantClient(url=settings.QDRANT_URL)
    cols = client.get_collections()
    names = [c.name for c in cols.collections]
    print('Existing collections:', names)
    collection_name = settings.QDRANT_COLLECTION_NAME
    if collection_name not in names:
        print('Creating collection', collection_name)
        client.recreate_collection(
            collection_name=collection_name,
            vectors_config=rest.VectorParams(size=384, distance=rest.Distance.COSINE),
        )
        print('Collection created')
    else:
        print('Collection exists')
    # show details
    info = client.get_collection(collection_name)
    print('Collection info:', info)
except Exception:
    print('ERROR CONNECTING/SETTING QDRANT')
    traceback.print_exc()
