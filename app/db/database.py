from sqlalchemy import create_engine, inspect, text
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


def ensure_additive_schema():
	"""Create new tables and add only missing columns for older demo databases."""
	from app.models import Candidate, Education, Experience, Project
	Base.metadata.create_all(bind=engine)
	inspector = inspect(engine)
	columns = {
		"candidates": {"location": "VARCHAR", "password_hash": "VARCHAR"},
		"educations": {"specialization": "VARCHAR"},
		"experiences": {"duration": "VARCHAR", "experience_level": "VARCHAR"},
		"projects": {"outcome": "TEXT"},
		"profile_completeness": {"contradictory_fields": "JSON", "insufficient_evidence": "JSON"},
		"role_recommendations": {"seniority": "VARCHAR", "evidence": "JSON"},
	}
	with engine.begin() as connection:
		for table, additions in columns.items():
			existing = {column["name"] for column in inspector.get_columns(table)}
			for name, data_type in additions.items():
				if name not in existing:
					connection.execute(text(f"ALTER TABLE {table} ADD COLUMN {name} {data_type}"))
