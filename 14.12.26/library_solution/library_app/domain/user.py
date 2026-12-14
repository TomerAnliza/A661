from typing import ClassVar

from pydantic import BaseModel, ConfigDict

from library_app.domain.validators import NonEmptyText


class User(BaseModel):
    model_config = ConfigDict(validate_assignment=True)

    MAX_BOOKS: ClassVar[int] = 3

    user_id: NonEmptyText
    name: NonEmptyText
    borrowed_isbns: list[str] = []

    def __str__(self) -> str:
        return f"{self.name} (ID: {self.user_id}) - borrowed: {self.borrowed_isbns}"
