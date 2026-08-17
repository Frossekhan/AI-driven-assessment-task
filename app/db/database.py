from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

# use configured DATABASE_URL and require it to be reachable for the demo
engine = create_engine(settings.DATABASE_URL, echo=False)
# test connection explicitly; raise on failure so demos/integration tests fail fast
try:
	with engine.connect() as conn:
		pass
except Exception as e:
	logger.error('Could not connect to configured DATABASE_URL: %s', e)
	raise

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()
