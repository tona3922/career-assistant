from alembic import context

from app.core.config import load_settings
from app.core.db import Base, build_engine

# Import each module's models here so autogenerate can see its tables, e.g.
# from app.modules.identity import models as identity_models

if context.is_offline_mode():
    raise SystemExit("Offline migrations are not supported.")

engine = build_engine(load_settings())
with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
engine.dispose()
