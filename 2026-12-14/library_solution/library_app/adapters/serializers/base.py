from typing import Protocol

from library_app.domain.library import LibraryData


class SerializationError(ValueError):
    """The serialized document cannot represent valid library data."""


class LibrarySerializer(Protocol):
    """A strategy converts library data to text and back, without file access."""

    def dumps(self, data: LibraryData) -> str: ...

    def loads(self, text: str) -> LibraryData:
        """Return validated data or raise SerializationError."""
        ...
