from typing import Annotated

from pydantic import AfterValidator


def validate_isbn(value: str) -> str:
    """Normalize an ISBN and check the exercise's 13-digit rule."""
    value = value.strip()
    if len(value) != 13 or not value.isdecimal():
        raise ValueError("must be exactly 13 digits")
    return value


ISBN = Annotated[str, AfterValidator(validate_isbn)]
