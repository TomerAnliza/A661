import csv
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch

from library_app.adapters.file_storage import FileStorage
from library_app.adapters.serializers import (
    CsvSerializer,
    JsonSerializer,
    SerializationError,
)
from library_app.domain.book import Book
from library_app.domain.library import LibraryData
from library_app.domain.user import User
from library_app.main import main

STRATEGIES = {"json": JsonSerializer, "csv": CsvSerializer}


class SerializationTests(unittest.TestCase):
    def setUp(self):
        self.data = LibraryData(
            books=[
                Book(
                    isbn="0000000000001",
                    title='ספר, "אחד" <&>\r\nהמשך',
                    author="מחבר",
                    pages=42,
                    category="fiction",
                    is_available=False,
                ),
                Book(
                    isbn="0000000000002",
                    title="Two",
                    author="Author",
                    pages=1,
                    category="history",
                    is_available=False,
                ),
                Book(
                    isbn="0000000000003",
                    title="Three",
                    author="Author",
                    pages=2,
                    category="science",
                ),
            ],
            users=[
                User(
                    user_id="001",
                    name='דנה, "כהן" & לוי',
                    borrowed_isbns=["0000000000001", "0000000000002"],
                ),
                User(user_id="002", name="Alex"),
            ],
        )

    def test_every_strategy_round_trips_full_data(self):
        for name, factory in STRATEGIES.items():
            with self.subTest(format=name):
                serializer = factory()
                restored = serializer.loads(serializer.dumps(self.data))
                self.assertEqual(restored.model_dump(), self.data.model_dump())

    def test_empty_library_round_trips(self):
        data = LibraryData(books=[], users=[])
        for name, factory in STRATEGIES.items():
            with self.subTest(format=name):
                serializer = factory()
                self.assertEqual(
                    serializer.loads(serializer.dumps(data)).model_dump(), data.model_dump()
                )

    def test_file_storage_works_with_every_strategy(self):
        with tempfile.TemporaryDirectory() as folder:
            for name, factory in STRATEGIES.items():
                with self.subTest(format=name):
                    storage = FileStorage(Path(folder) / f"library.{name}", factory())
                    self.assertEqual(storage.load().model_dump(), {"books": [], "users": []})
                    storage.save(self.data)
                    self.assertEqual(storage.load().model_dump(), self.data.model_dump())

    def test_storage_delegates_to_an_injected_strategy(self):
        serializer = Mock()
        serializer.dumps.return_value = "custom format"
        serializer.loads.return_value = self.data
        with tempfile.TemporaryDirectory() as folder:
            storage = FileStorage(Path(folder) / "custom.data", serializer)
            storage.save(self.data)
            self.assertIs(storage.load(), self.data)
        serializer.dumps.assert_called_once_with(self.data)
        serializer.loads.assert_called_once_with("custom format")

    def test_failed_serialization_does_not_truncate_file(self):
        serializer = Mock()
        serializer.dumps.side_effect = SerializationError("invalid data")
        with tempfile.TemporaryDirectory() as folder:
            filename = Path(folder) / "library.data"
            filename.write_text("original", encoding="utf-8")
            with self.assertRaises(SerializationError):
                FileStorage(filename, serializer).save(self.data)
            self.assertEqual(filename.read_text(encoding="utf-8"), "original")

    def test_malformed_documents_raise_a_common_error(self):
        for name, factory in STRATEGIES.items():
            with self.subTest(format=name), self.assertRaises(SerializationError):
                factory().loads("not a library document")

    def test_model_validation_applies_to_all_formats(self):
        # model_construct deliberately creates bad input to exercise deserialization.
        invalid = LibraryData.model_construct(
            books=[self.data.books[0].model_copy(update={"pages": -1})],
            users=[],
        )
        for name, factory in STRATEGIES.items():
            with self.subTest(format=name), self.assertRaises(SerializationError):
                serializer = factory()
                serializer.loads(serializer.dumps(invalid))

    def test_csv_rejects_bad_rows_and_lists(self):
        serializer = CsvSerializer()
        rows = list(csv.reader(io.StringIO(serializer.dumps(self.data))))
        for column, value in [
            ("record_type", "other"),
            ("borrowed_isbns", "broken"),
            ("borrowed_isbns", '"not a list"'),
        ]:
            with self.subTest(column=column, value=value):
                changed = [row[:] for row in rows]
                changed[4][rows[0].index(column)] = value
                output = io.StringIO(newline="")
                csv.writer(output).writerows(changed)
                with self.assertRaises(SerializationError):
                    serializer.loads(output.getvalue())
        with self.assertRaises(SerializationError):
            serializer.loads(serializer.dumps(self.data) + "book,too,few,columns\n")

    def test_cli_selects_each_strategy_and_saves(self):
        with tempfile.TemporaryDirectory() as folder:
            for name, factory in STRATEGIES.items():
                with self.subTest(format=name):
                    filename = Path(folder) / f"library.{name}"
                    storage = FileStorage(filename, factory())
                    storage.save(self.data)
                    with (
                        patch("builtins.input", side_effect=["4", "001", "0000000000001", "7"]),
                        redirect_stdout(io.StringIO()),
                    ):
                        main(["--format", name, "--file", str(filename)])
                    restored = storage.load()
                    self.assertTrue(restored.books[0].is_available)
                    self.assertEqual(restored.users[0].borrowed_isbns, ["0000000000002"])

    def test_cli_leaves_invalid_files_untouched(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in STRATEGIES:
                with self.subTest(format=name):
                    filename = Path(folder) / f"library.{name}"
                    filename.write_text("broken", encoding="utf-8")
                    output = io.StringIO()
                    with patch("builtins.input") as read_input, redirect_stdout(output):
                        main(["--format", name, "--file", str(filename)])
                    read_input.assert_not_called()
                    self.assertIn("The file was not changed", output.getvalue())
                    self.assertEqual(filename.read_text(encoding="utf-8"), "broken")


if __name__ == "__main__":
    unittest.main()
