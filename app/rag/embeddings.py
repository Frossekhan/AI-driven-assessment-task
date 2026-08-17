from app.core.config import settings
from typing import List
import hashlib

_model = None


def get_model():
    global _model
    if _model is None:
        try:
            from sentence_transformers import SentenceTransformer
            _model = SentenceTransformer(settings.EMBEDDING_MODEL)
        except Exception:
            _model = None
    return _model


def _fallback_vector(text: str, dim: int = 384):
    # Deterministic pseudo-embedding based on repeated sha256 hashes.
    vals = []
    state = text.encode('utf-8')
    while len(vals) < dim:
        state = hashlib.sha256(state).digest()
        for i in range(0, len(state), 4):
            if len(vals) >= dim:
                break
            chunk = state[i:i+4]
            intval = int.from_bytes(chunk, 'big', signed=False)
            vals.append((intval / 0xFFFFFFFF) * 2 - 1)
    return vals


def embed_text(text: str):
    model = get_model()
    if model is not None:
        vec = model.encode([text])[0]
        return vec.tolist()
    # fallback when sentence-transformers isn't available
    return _fallback_vector(text)


def embed_documents(texts: List[str]):
    model = get_model()
    if model is not None:
        vecs = model.encode(texts)
        return [v.tolist() for v in vecs]
    return [_fallback_vector(t) for t in texts]
