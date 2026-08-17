from app.rag.embeddings import embed_text


def retrieve_relevant_resume_context(candidate_id: int, query: str, top_k: int = 5):
    try:
        vec = embed_text(query)
    except Exception:
        return []
    # lazy instantiate qdrant service (optional dependency)
    try:
        from app.rag.qdrant_client import QdrantService
        qdrant = QdrantService()
    except Exception:
        qdrant = None
    if not qdrant:
        return []
    # build filter
    flt = {"must": [{"key": "candidate_id", "match": {"value": candidate_id}}]}
    res = qdrant.search_similar(vec, top_k=top_k, filter=flt)
    contexts = []
    for r in res:
        payload = r.payload
        contexts.append({'section': payload.get('section'), 'text': payload.get('text'), 'score': r.score})
    return contexts
