import csv
import io
import json

from library_app.adapters.serializers.base import SerializationError
from library_app.domain.library import LibraryData

BOOK_FIELDS: tuple[str, ...] = ("isbn", "title", "author", "pages", "category", "is_available")
USER_FIELDS: tuple[str, ...] = ("user_id", "name", "borrowed_isbns")
FIELDNAMES: tuple[str, ...] = ("record_type", *BOOK_FIELDS, *USER_FIELDS)


class CsvSerializer:
    """One row per book/user; list-valued cells use JSON inside CSV quoting."""

    def dumps(self, data: LibraryData) -> str:
        output = io.StringIO(newline="")
        writer = csv.DictWriter(output, fieldnames=FIELDNAMES)
        writer.writeheader()
        for book in data.books:
            writer.writerow({"record_type": "book", **book.model_dump()})
        for user in data.users:
            row = user.model_dump()
            row["borrowed_isbns"] = json.dumps(user.borrowed_isbns, ensure_ascii=False)
            writer.writerow({"record_type": "user", **row})
        return output.getvalue()

    def loads(self, text: str) -> LibraryData:
        try:
            reader = csv.DictReader(io.StringIO(text, newline=""), strict=True)
            if reader.fieldnames != list(FIELDNAMES):
                raise ValueError("unexpected CSV header")
            books = []
            users = []
            for row in reader:
                if None in row or None in row.values():
                    raise ValueError(f"wrong column count at line {reader.line_num}")
                if row["record_type"] == "book":
                    if any(row[field] for field in USER_FIELDS):
                        raise ValueError("a book row cannot contain user fields")
                    books.append({field: row[field] for field in BOOK_FIELDS})
                elif row["record_type"] == "user":
                    if any(row[field] for field in BOOK_FIELDS):
                        raise ValueError("a user row cannot contain book fields")
                    user: dict[str, object] = {field: row[field] for field in USER_FIELDS}
                    user["borrowed_isbns"] = json.loads(row["borrowed_isbns"])
                    users.append(user)
                else:
                    raise ValueError(f"unknown record type: {row['record_type']!r}")
            return LibraryData.model_validate({"books": books, "users": users})
        except (ValueError, csv.Error) as error:
            raise SerializationError(f"Invalid CSV library: {error}") from error
