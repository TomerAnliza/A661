import io
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import Mock, patch

from pydantic import ValidationError

from library_app.adapters.console_menu import run_menu
from library_app.adapters.file_storage import FileStorage
from library_app.adapters.serializers import JsonSerializer
from library_app.domain.book import Book
from library_app.domain.errors import (
    BookAlreadyBorrowedError,
    BookNotBorrowedError,
    BookNotFoundError,
    BorrowLimitExceededError,
    DuplicateBookError,
    DuplicateUserError,
    EmptySearchError,
    LibraryError,
    UserNotFoundError,
)
from library_app.domain.library import Library, LibraryData
from library_app.domain.user import User

PROJECT_ROOT = Path(__file__).resolve().parents[1]


class LibraryAppTests(unittest.TestCase):
    def setUp(self):
        self.book = Book(
            isbn=" 9780132350884 ",
            title=" Clean Code ",
            author=" Martin ",
            pages=464,
            category="science",
        )
        self.user = User(user_id=" u1 ", name=" Dana ")
        self.library = Library(LibraryData(books=[self.book], users=[self.user]))

    def test_shared_validation_and_assignment(self):
        self.assertEqual(self.book.title, "Clean Code")
        self.assertEqual(self.book.isbn, "9780132350884")
        self.assertEqual((self.user.user_id, self.user.name), ("u1", "Dana"))
        for model, field, value in [
            (self.book, "title", "  "),
            (self.book, "isbn", "invalid"),
            (self.user, "name", "  "),
        ]:
            with self.subTest(field=field), self.assertRaises(ValidationError):
                setattr(model, field, value)

    def test_rejected_operations_preserve_state(self):
        for error_type, action in [
            (DuplicateBookError, lambda: self.library.add_book(self.book)),
            (DuplicateUserError, lambda: self.library.add_user(self.user)),
            (BookNotFoundError, lambda: self.library.find_book("missing")),
            (UserNotFoundError, lambda: self.library.find_user("missing")),
            (EmptySearchError, lambda: self.library.search_books("  ")),
            (BookNotBorrowedError, lambda: self.library.return_book("u1", self.book.isbn)),
        ]:
            with self.subTest(error=error_type.__name__):
                before = self.library.data.model_dump()
                with self.assertRaises(error_type):
                    action()
                self.assertTrue(issubclass(error_type, LibraryError))
                self.assertEqual(self.library.data.model_dump(), before)

    def test_borrow_return_and_limit(self):
        self.library.borrow_book("u1", self.book.isbn)
        with self.assertRaises(BookAlreadyBorrowedError):
            self.library.borrow_book("u1", self.book.isbn)
        self.library.return_book("u1", self.book.isbn)
        self.assertTrue(self.book.is_available)
        self.assertEqual(self.user.borrowed_isbns, [])
        for number in range(User.MAX_BOOKS):
            book = Book.model_validate({**self.book.model_dump(), "isbn": f"{number:013d}"})
            self.library.add_book(book)
            self.library.borrow_book("u1", book.isbn)
        before = self.library.data.model_dump()
        with self.assertRaises(BorrowLimitExceededError):
            self.library.borrow_book("u1", self.book.isbn)
        self.assertEqual(self.library.data.model_dump(), before)

    def test_console_retries_failed_save_without_storage(self):
        save = Mock(side_effect=[OSError("disk full"), None])
        output = io.StringIO()
        with patch("builtins.input", side_effect=["7", "7"]), redirect_stdout(output):
            run_menu(self.library, save)
        self.assertEqual(save.call_count, 2)
        self.assertIn("disk full", output.getvalue())
        self.assertIn("Goodbye!", output.getvalue())

    def test_json_round_trip(self):
        with tempfile.TemporaryDirectory() as folder:
            filename = str(Path(folder) / "library.json")
            storage = FileStorage(filename, JsonSerializer())
            self.assertEqual(storage.load().books, [])
            self.library.borrow_book("u1", self.book.isbn)
            storage.save(self.library.data)
            self.assertEqual(storage.load().model_dump(), self.library.data.model_dump())

    def test_entry_point_loads_returns_and_saves(self):
        with tempfile.TemporaryDirectory() as folder:
            filename = Path(folder) / "library.json"
            filename.write_bytes((PROJECT_ROOT / "library.json").read_bytes())
            result = subprocess.run(
                [sys.executable, "-m", "library_app.main"],
                input="4\nu1\n9780132350884\n7\n",
                text=True,
                capture_output=True,
                cwd=folder,
                env={**os.environ, "PYTHONPATH": str(PROJECT_ROOT)},
                timeout=10,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Returned: Clean Code", result.stdout)
            saved = Library(FileStorage(filename, JsonSerializer()).load())
            self.assertTrue(saved.find_book("9780132350884").is_available)
            self.assertNotIn("9780132350884", saved.find_user("u1").borrowed_isbns)


if __name__ == "__main__":
    unittest.main()
