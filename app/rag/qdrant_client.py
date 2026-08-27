"""Vector-store implementations used by the RAG pipeline.

The in-memory store is intentionally explicit (VECTOR_STORE_PROVIDER=memory). It
keeps unit tests offline; deployments and Qdrant integration checks use
VECTOR_STORE_PROVIDER=qdrant.
"""
from dataclasses import dataclass
from math import sqrt
from typing import Any, Dict, List

from app.core.config import settings


@dataclass
class SearchResult:
    payload: Dict[str, Any]
    score: float


_memory_collections: Dict[str, Dict[int, Dict[str, Any]]] = {}
_memory_dimensions: Dict[str, int] = {}


class InMemoryVectorStore:
    def __init__(self):
        self.collection = settings.QDRANT_COLLECTION_NAME

    def create_collection(self, vector_size: int) -> None:
        existing = _memory_dimensions.get(self.collection)
        if existing is not None and existing != vector_size:
            raise ValueError(f"Collection {self.collection} uses dimension {existing}, not {vector_size}")
        _memory_dimensions[self.collection] = vector_size
        _memory_collections.setdefault(self.collection, {})

    def upsert_resume_chunks(self, vectors: List[Dict]) -> None:
        self.create_collection(settings.EMBEDDING_DIMENSION)
        collection = _memory_collections[self.collection]
        for point in vectors:
            vector = point["vector"]
            if len(vector) != _memory_dimensions[self.collection]:
                raise ValueError("Vector dimension does not match collection dimension")
            collection[int(point["id"])] = point

    def search_similar(self, vector, top_k: int = 5, filter=None) -> List[SearchResult]:
        self.create_collection(settings.EMBEDDING_DIMENSION)
        candidate_id = None
        if filter:
            try:
                candidate_id = filter["must"][0]["match"]["value"]
            except (KeyError, IndexError, TypeError):
                pass
        vector_norm = sqrt(sum(value * value for value in vector)) or 1.0
        results = []
        for point in _memory_collections[self.collection].values():
            if candidate_id is not None and point["payload"].get("candidate_id") != candidate_id:
                continue
            point_vector = point["vector"]
            score = sum(a * b for a, b in zip(vector, point_vector)) / (vector_norm * (sqrt(sum(v * v for v in point_vector)) or 1.0))
            results.append(SearchResult(payload=point["payload"], score=score))
        return sorted(results, key=lambda item: item.score, reverse=True)[:top_k]

    def delete_candidate_vectors(self, candidate_id: int) -> None:
        collection = _memory_collections.get(self.collection, {})
        for point_id in [key for key, point in collection.items() if point["payload"].get("candidate_id") == candidate_id]:
            del collection[point_id]


class QdrantVectorStore:
    def __init__(self):
        try:
            from qdrant_client import QdrantClient
        except ImportError as exc:
            raise RuntimeError("qdrant-client package is not installed") from exc
        self.collection = settings.QDRANT_COLLECTION_NAME
        self.client = QdrantClient(url=settings.QDRANT_URL, api_key=settings.QDRANT_API_KEY or None, timeout=settings.QDRANT_TIMEOUT_SECONDS)

    def create_collection(self, vector_size: int) -> None:
        from qdrant_client.http import models
        try:
            collections = self.client.get_collections().collections
        except Exception as exc:
            raise RuntimeError(
                f"Unable to connect to Qdrant at {settings.QDRANT_URL} within "
                f"{settings.QDRANT_TIMEOUT_SECONDS} seconds"
            ) from exc
        names = {item.name for item in collections}
        if self.collection not in names:
            self.client.create_collection(self.collection, vectors_config=models.VectorParams(size=vector_size, distance=models.Distance.COSINE))
            return
        try:
            info = self.client.get_collection(self.collection)
        except Exception as exc:
            raise RuntimeError(f"Unable to inspect Qdrant collection {self.collection}") from exc
        configured_size = info.config.params.vectors.size
        if configured_size != vector_size:
            raise RuntimeError(f"Qdrant collection {self.collection} has dimension {configured_size}; expected {vector_size}")

    def upsert_resume_chunks(self, vectors: List[Dict]) -> None:
        from qdrant_client.http import models
        self.create_collection(settings.EMBEDDING_DIMENSION)
        points = [models.PointStruct(id=item["id"], vector=item["vector"], payload=item["payload"]) for item in vectors]
        self.client.upsert(collection_name=self.collection, points=points, wait=True)

    def search_similar(self, vector, top_k: int = 5, filter=None):
        from qdrant_client.http import models
        query_filter = None
        if filter:
            conditions = [models.FieldCondition(key=item["key"], match=models.MatchValue(value=item["match"]["value"])) for item in filter.get("must", [])]
            query_filter = models.Filter(must=conditions)
        return self.client.query_points(collection_name=self.collection, query=vector, limit=top_k, query_filter=query_filter).points

    def delete_candidate_vectors(self, candidate_id: int) -> None:
        from qdrant_client.http import models
        selector = models.FilterSelector(filter=models.Filter(must=[models.FieldCondition(key="candidate_id", match=models.MatchValue(value=candidate_id))]))
        self.client.delete(collection_name=self.collection, points_selector=selector)


class QdrantService:
    """Compatibility facade selecting the configured vector store."""
    def __init__(self):
        provider = settings.VECTOR_STORE_PROVIDER.lower()
        if provider in {"memory", "test", "in-memory"}:
            self._store = InMemoryVectorStore()
        elif provider == "qdrant":
            self._store = QdrantVectorStore()
        else:
            raise ValueError(f"Unsupported VECTOR_STORE_PROVIDER: {settings.VECTOR_STORE_PROVIDER}")
        self.collection = self._store.collection

    def create_collection(self, vector_size: int):
        return self._store.create_collection(vector_size)

    def upsert_resume_chunks(self, vectors: List[Dict]):
        return self._store.upsert_resume_chunks(vectors)

    def search_similar(self, vector, top_k=5, filter=None):
        return self._store.search_similar(vector, top_k, filter)

    def delete_candidate_vectors(self, candidate_id: int):
        return self._store.delete_candidate_vectors(candidate_id)
