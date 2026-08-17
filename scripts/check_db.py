from app.core.config import settings
from sqlalchemy import create_engine
import traceback

print('DATABASE_URL=', settings.DATABASE_URL)
try:
    eng = create_engine(settings.DATABASE_URL)
    with eng.connect() as conn:
        print('CONNECTED: success')
        # list tables
        res = conn.execute("SELECT tablename FROM pg_catalog.pg_tables WHERE schemaname='public';")
        tables = [r[0] for r in res]
        print('tables:', tables)
except Exception as e:
    print('ERROR CONNECTING')
    traceback.print_exc()
