"""Write the API contract to openapi.json, without a running server or database.

Run from backend/: uv run python -m app.export_openapi
"""

import json
from pathlib import Path

from app.core.config import Settings
from app.main import create_app

OUTPUT = Path(__file__).resolve().parents[1] / "openapi.json"


def main() -> None:
    # Creating the app never connects, so this placeholder URL is enough.
    settings = Settings.model_validate(
        {"environment": "test", "database_url": "postgresql+psycopg://localhost/none"}
    )
    schema = create_app(settings).openapi()
    OUTPUT.write_text(json.dumps(schema, indent=2) + "\n")


if __name__ == "__main__":
    main()
