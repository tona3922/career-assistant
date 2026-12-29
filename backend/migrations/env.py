from alembic import context
from sqlalchemy import Connection

from app.core.config import load_settings
from app.core.db import Base, build_engine

# Import each module's models so autogenerate can see its tables.
from app.modules.career_profile import models as career_profile_models  # noqa: F401
from app.modules.identity import models as identity_models  # noqa: F401
from app.modules.roadmap import models as roadmap_models  # noqa: F401
from app.modules.skills import models as skills_models  # noqa: F401


def run(connection: Connection) -> None:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()


if context.is_offline_mode():
    raise SystemExit("Offline migrations are not supported.")

# Tests pass their own connection; otherwise use the app's settings.
test_connection = context.config.attributes.get("connection")
if test_connection is not None:
    run(test_connection)
else:
    engine = build_engine(load_settings())
    with engine.connect() as connection:
        run(connection)
    engine.dispose()
