"""Manage accounts from the terminal. Run from backend/:

uv run python -m app.modules.identity.cli create-user you@example.com
uv run python -m app.modules.identity.cli set-password you@example.com
"""

import argparse
from getpass import getpass

from pydantic import EmailStr, TypeAdapter, ValidationError
from sqlalchemy.orm import Session

from app.core.config import load_settings
from app.core.db import build_engine
from app.core.errors import AppError
from app.modules.identity import service


def main() -> None:
    parser = argparse.ArgumentParser(description="Manage accounts.")
    parser.add_argument("command", choices=["create-user", "set-password"])
    parser.add_argument("email")
    args = parser.parse_args()

    try:
        email = TypeAdapter(EmailStr).validate_python(args.email)
    except ValidationError:
        raise SystemExit("That is not a valid email address.") from None

    # Prompt instead of taking an argument, which would stay in shell history.
    password = getpass("Password (at least 12 characters): ")
    if getpass("Repeat password: ") != password:
        raise SystemExit("The passwords do not match.")

    engine = build_engine(load_settings())
    try:
        with Session(engine) as session:
            if args.command == "create-user":
                service.create_user(session, email, password)
                print(f"Created {email}.")
            else:
                service.set_password(session, email, password)
                print(f"Changed the password for {email} and signed out all browsers.")
    except AppError as exc:
        raise SystemExit(exc.message) from None
    finally:
        engine.dispose()


if __name__ == "__main__":
    main()
