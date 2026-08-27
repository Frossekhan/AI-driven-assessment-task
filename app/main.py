from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.api import resume, interview, technical, assessment, ranking, auth, candidate
from app.core.config import settings
from app.db.database import Base, engine, ensure_additive_schema

app = FastAPI(title='AI Resume Assessment')

# serve a simple static UI at /ui
app.mount("/ui", StaticFiles(directory="app/static", html=True), name="ui")


@app.on_event('startup')
def startup():
    # create DB tables on startup
    ensure_additive_schema()
    # ensure Qdrant collection exists for embeddings
    try:
        from app.rag.qdrant_client import QdrantService
        qs = QdrantService()
        qs.create_collection(vector_size=settings.EMBEDDING_DIMENSION)
    except Exception:
        # log but don't fail startup; collection may be created via script
        pass


@app.get('/')
def root():
    return {"message": "AI Resume Assessment System", "status": "running"}


@app.get('/health')
def health():
    return {"status": "healthy"}


app.include_router(resume.router)
app.include_router(interview.router)
app.include_router(technical.router)
app.include_router(assessment.router)
app.include_router(ranking.router)
app.include_router(auth.router)
app.include_router(candidate.router)
