import argparse

from library_app.adapters.console_menu import run_menu
from library_app.adapters.file_storage import FileStorage
from library_app.adapters.serializers import (
    CsvSerializer,
    JsonSerializer,
    LibrarySerializer,
    SerializationError,
)
from library_app.domain.library import Library

SERIALIZERS: dict[str, type[LibrarySerializer]] = {
    "json": JsonSerializer,
    "csv": CsvSerializer,
}


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Manage a library.")
    parser.add_argument("--format", choices=SERIALIZERS, default="json")
    parser.add_argument("--file", default=None, help="Data path (default: library.<format>)")
    args = parser.parse_args(argv)
    filename = args.file or f"library.{args.format}"
    storage = FileStorage(filename, SERIALIZERS[args.format]())
    try:
        data = storage.load()
    except (SerializationError, UnicodeError) as error:
        print(f"Invalid {filename}. The file was not changed.")
        print(error)
        return
    except OSError as error:
        print(f"Could not read {filename}: {error}")
        return

    library = Library(data)

    def save() -> None:
        storage.save(library.data)

    run_menu(library, save)


if __name__ == "__main__":
    main()
