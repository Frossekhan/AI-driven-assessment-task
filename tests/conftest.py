import pytest

from app.core.config import settings


@pytest.fixture(autouse=True, scope="session")
def deterministic_test_providers():
    original = {
        "VECTOR_STORE_PROVIDER": settings.VECTOR_STORE_PROVIDER,
        "EMBEDDING_PROVIDER": settings.EMBEDDING_PROVIDER,
        "EMBEDDING_ALLOW_DOWNLOADS": settings.EMBEDDING_ALLOW_DOWNLOADS,
        "LLM_PROVIDER": settings.LLM_PROVIDER,
    }
    settings.VECTOR_STORE_PROVIDER = "memory"
    settings.EMBEDDING_PROVIDER = "test"
    settings.EMBEDDING_ALLOW_DOWNLOADS = False
    settings.LLM_PROVIDER = "mock"
    yield
    for key, value in original.items():
        setattr(settings, key, value)
