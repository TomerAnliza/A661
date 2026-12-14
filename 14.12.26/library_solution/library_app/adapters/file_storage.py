from pathlib import Path

from library_app.adapters.serializers.base import LibrarySerializer
from library_app.domain.library import LibraryData


class FileStorage:
    """The Strategy context: handles files and delegates the text format."""

    def __init__(self, filename: str | Path, serializer: LibrarySerializer) -> None:
        self.path = Path(filename)
        self.serializer = serializer

    def load(self) -> LibraryData:
        try:
            with self.path.open("r", encoding="utf-8", newline="") as file:
                text = file.read()
        except FileNotFoundError:
            return LibraryData(books=[], users=[])
        return self.serializer.loads(text)

    def save(self, data: LibraryData) -> None:
        text = self.serializer.dumps(data)
        with self.path.open("w", encoding="utf-8", newline="") as file:
            file.write(text)
