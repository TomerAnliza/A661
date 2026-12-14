from pydantic import ValidationError

from library_app.adapters.serializers.base import SerializationError
from library_app.domain.library import LibraryData


class JsonSerializer:
    def dumps(self, data: LibraryData) -> str:
        return data.model_dump_json(indent=2)

    def loads(self, text: str) -> LibraryData:
        try:
            return LibraryData.model_validate_json(text)
        except ValidationError as error:
            raise SerializationError(f"Invalid JSON library: {error}") from error
