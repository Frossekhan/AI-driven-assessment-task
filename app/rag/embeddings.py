import hashlib
from typing import List, Protocol

from app.core.config import settings


class EmbeddingProvider(Protocol):
    def embed_documents(self, texts: List[str]) -> List[List[float]]: ...


class DeterministicTestEmbeddingProvider:
    """Offline, reproducible embeddings used for tests and local development."""
    def __init__(self, dimension: int):
        self.dimension = dimension

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        return [_fallback_vector(text, self.dimension) for text in texts]


class RealEmbeddingProvider:
    """SentenceTransformers-backed embeddings for explicitly configured deployments."""
    def __init__(self):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer(
            settings.EMBEDDING_MODEL,
            local_files_only=not settings.EMBEDDING_ALLOW_DOWNLOADS,
        )

    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        vectors = self.model.encode(texts)
        result = [vector.tolist() for vector in vectors]
        if any(len(vector) != settings.EMBEDDING_DIMENSION for vector in result):
            raise ValueError("Embedding model dimension does not match EMBEDDING_DIMENSION")
        return result


_provider: EmbeddingProvider | None = None


def get_embedding_provider() -> EmbeddingProvider:
    global _provider
    if _provider is None:
        provider = settings.EMBEDDING_PROVIDER.lower()
        if provider in {"test", "deterministic", "memory"}:
            _provider = DeterministicTestEmbeddingProvider(settings.EMBEDDING_DIMENSION)
        elif provider == "real":
            _provider = RealEmbeddingProvider()
        else:
            raise ValueError(f"Unsupported EMBEDDING_PROVIDER: {settings.EMBEDDING_PROVIDER}")
    return _provider


def _fallback_vector(text: str, dim: int = 384) -> List[float]:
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
    return get_embedding_provider().embed_documents([text])[0]


def embed_documents(texts: List[str]):
    return get_embedding_provider().embed_documents(texts)
