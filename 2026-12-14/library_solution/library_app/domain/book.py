from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from library_app.domain.validators import ISBN, NonEmptyText


class Book(BaseModel):
    model_config = ConfigDict(validate_assignment=True)

    isbn: ISBN
    title: NonEmptyText
    author: NonEmptyText
    pages: Annotated[int, Field(gt=0)]
    category: Literal["fiction", "science", "history"]
    is_available: bool = True

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Book):
            return NotImplemented
        return self.isbn == other.isbn

    def __hash__(self) -> int:
        return hash(self.isbn)

    def __str__(self) -> str:
        status = "available" if self.is_available else "borrowed"
        return f"{self.title} by {self.author} ({self.isbn}) - {status}"
