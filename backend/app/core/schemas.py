"""Text field types shared by the modules' request schemas."""

from typing import Annotated

from pydantic import BeforeValidator, StringConstraints


def _blank_to_none(value: object) -> object:
    # Forms send "" for an empty field; store "no value" one way only.
    return None if isinstance(value, str) and not value.strip() else value


ShortText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)
]
OptionalShortText = Annotated[ShortText | None, BeforeValidator(_blank_to_none)]
OptionalLongText = Annotated[
    Annotated[str, StringConstraints(strip_whitespace=True, max_length=5000)] | None,
    BeforeValidator(_blank_to_none),
]
