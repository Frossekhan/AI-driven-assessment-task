from app.core.config import settings
from app.rag.chunker import Chunker
from app.rag.embeddings import embed_documents
from qdrant_client import QdrantClient
from app.db.session import SessionLocal
from app.models.resume import Resume
from app.models.candidate import Candidate
import traceback

collection = settings.QDRANT_COLLECTION_NAME
client = QdrantClient(url=settings.QDRANT_URL)

def index_resume(resume_id: int):
    db = SessionLocal()
    try:
        r = db.query(Resume).filter(Resume.id==resume_id).first()
        if not r:
            print('Resume not found', resume_id)
            return
        text = r.raw_text or ''
        chunks = Chunker.chunk_resume(text)
        texts = [c['text'] for c in chunks]
        vecs = embed_documents(texts)
        # fetch candidate name
        cand = db.query(Candidate).filter(Candidate.id==r.candidate_id).first()
        candidate_name = cand.name if cand else None
        points = []
        for i,(c, v) in enumerate(zip(chunks, vecs)):
            pid = resume_id*1000 + i
            payload = {'candidate_id': r.candidate_id, 'candidate_name': candidate_name, 'section': c.get('section'), 'text': c.get('text'), 'resume_id': resume_id}
            points.append({'id': pid, 'vector': v, 'payload': payload})
        client.upsert(collection_name=collection, points=points)
        print('Upserted', len(points), 'points for resume', resume_id)
    except Exception:
        print('ERROR indexing resume')
        traceback.print_exc()
    finally:
        db.close()

if __name__ == '__main__':
    index_resume(1)
