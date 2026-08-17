from app.core.config import settings
from app.rag.embeddings import embed_text
from qdrant_client import QdrantClient
import traceback

client = QdrantClient(url=settings.QDRANT_URL)
collection = settings.QDRANT_COLLECTION_NAME
try:
    text = 'Experienced Python developer with FastAPI and PostgreSQL.'
    vec = embed_text(text)
    print('vec dim', len(vec))
    # upsert
    point_id = 1
    payload = {'candidate_id': 123, 'section': 'summary', 'text': text}
    client.upsert(collection_name=collection, points=[{
        'id': point_id,
        'vector': vec,
        'payload': payload
    }])
    print('Upserted point', point_id)
    # search
    q = embed_text('What Python experience does this candidate have?')
    hits = client.query_points(collection_name=collection, query=q, limit=5, query_filter={"must":[{"key":"candidate_id","match":{"value":123}}]})
    print('Query response repr:', hits)
    # try common attributes
    if hasattr(hits, 'points'):
        pts = hits.points
    elif hasattr(hits, 'result'):
        pts = hits.result
    elif hasattr(hits, 'matches'):
        pts = hits.matches
    else:
        pts = None
    print('Points container type:', type(pts))
    if pts:
        for h in pts:
            # attributes vary by client version
            print('hit:', h)
except Exception:
    print('ERROR in upsert/search')
    traceback.print_exc()
