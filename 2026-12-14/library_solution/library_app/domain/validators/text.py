from typing import Annotated

from pydantic import AfterValidator


def clean_text(value: str) -> str:
    value = value.strip()
    if not value:
        raise ValueError("must not be empty")
    return value


NonEmptyText = Annotated[str, AfterValidator(clean_text)]
