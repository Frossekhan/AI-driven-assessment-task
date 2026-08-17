from app.core.config import settings
from typing import List, Dict


class QdrantService:
    def __init__(self):
        url = settings.QDRANT_URL
        api_key = settings.QDRANT_API_KEY or None
        self.collection = settings.QDRANT_COLLECTION_NAME
        # instantiate QdrantClient and raise if unavailable for integration tests
        try:
            from qdrant_client import QdrantClient
        except Exception as e:
            raise RuntimeError('qdrant-client package is not installed') from e
        try:
            self.client = QdrantClient(url=url, api_key=api_key)
        except Exception as e:
            raise RuntimeError(f'Could not connect to Qdrant at {url}') from e

    def create_collection(self, vector_size: int):
        if not self.client:
            raise RuntimeError('Qdrant client not available')
        if self.collection not in [c.name for c in self.client.get_collections().collections]:
            self.client.recreate_collection(collection_name=self.collection, vectors_config={"size": vector_size, "distance": "Cosine"})

    def upsert_resume_chunks(self, vectors: List[Dict]):
        # vectors: list of {id, vector, payload}
        if not self.client:
            raise RuntimeError('Qdrant client not available')
        self.client.upsert(collection_name=self.collection, points=vectors)

    def search_similar(self, vector, top_k=5, filter=None):
        if not self.client:
            return []
        try:
            # use query_points/query API compatible with qdrant-client
            resp = self.client.query_points(collection_name=self.collection, query=vector, limit=top_k, query_filter=filter)
            # resp may have .points or be a QueryResponse; normalize to list of scored points
            if hasattr(resp, 'points'):
                return resp.points
            if isinstance(resp, list):
                return resp
            # try 'result' or 'matches'
            if hasattr(resp, 'result'):
                return resp.result
            if hasattr(resp, 'matches'):
                return resp.matches
            return []
        except Exception:
            return []

    def delete_candidate_vectors(self, candidate_id: int):
        # naive: delete by payload
        if not self.client:
            raise RuntimeError('Qdrant client not available')
        self.client.delete(collection_name=self.collection, delete_filter={"must": [{"key": "candidate_id", "match": {"value": candidate_id}}]})
