from app.core.config import settings
from sqlalchemy import create_engine, inspect
import traceback

print('DATABASE_URL=', settings.DATABASE_URL)
try:
    engine = create_engine(settings.DATABASE_URL)
    with engine.connect() as conn:
        print('Postgres: CONNECTED')
        res = conn.exec_driver_sql("SELECT version();")
        print('PG version:', res.fetchone())
        res = conn.exec_driver_sql("SELECT 1")
        print('SELECT 1 ->', res.fetchone())
except Exception:
    print('ERROR CONNECTING TO POSTGRES')
    traceback.print_exc()

try:
    from app.db.database import engine as app_engine, Base
    insp = inspect(app_engine)
    tables = insp.get_table_names()
    print('Existing tables:', tables)
    # create tables if none
    if not tables:
        print('No tables found; importing models and creating tables via Base.metadata.create_all')
        # import all models so they register with Base.metadata
        import pkgutil
        import importlib
        import app.models
        pkg = app.models
        for _, modname, _ in pkgutil.iter_modules(pkg.__path__):
            importlib.import_module(f"app.models.{modname}")
        Base.metadata.create_all(bind=app_engine)
        # re-inspect after creating tables
        insp = inspect(app_engine)
        tables = insp.get_table_names()
        print('Tables after create_all:', tables)
except Exception:
    print('Could not inspect/create tables')
    traceback.print_exc()
