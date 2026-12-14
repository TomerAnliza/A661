from collections.abc import Callable
from enum import StrEnum

from pydantic import ValidationError

from library_app.adapters.serializers.base import SerializationError
from library_app.domain.book import Book
from library_app.domain.errors import (
    BookNotFoundError,
    BorrowLimitExceededError,
    LibraryError,
    UserNotFoundError,
)
from library_app.domain.library import Library
from library_app.domain.user import User


class MenuChoice(StrEnum):
    ADD_BOOK = "1"
    ADD_USER = "2"
    BORROW_BOOK = "3"
    RETURN_BOOK = "4"
    SHOW_AVAILABLE_BOOKS = "5"
    SEARCH_BOOKS = "6"
    SAVE_AND_EXIT = "7"


def show_books(books: list[Book]) -> None:
    if not books:
        print("No books found.")
    for book in books:
        print(book)


def run_menu(library: Library, save: Callable[[], None]) -> None:
    """Interact with the user; persistence is supplied by the entry point."""
    while True:
        print(
            "\n===== Library Menu =====\n"
            "1. Add book\n"
            "2. Add user\n"
            "3. Borrow book\n"
            "4. Return book\n"
            "5. Show available books\n"
            "6. Search books\n"
            "7. Save and exit\n"
            "========================"
        )
        choice = input("Enter choice: ").strip()

        try:
            match choice:
                case MenuChoice.ADD_BOOK:
                    raw = {
                        "isbn": input("ISBN (13 digits): "),
                        "title": input("Title: "),
                        "author": input("Author: "),
                        "pages": input("Pages: "),
                        "category": input("Category (fiction/science/history): "),
                    }
                    book = Book.model_validate(raw)
                    library.add_book(book)
                    print(f"Book added: {book}")

                case MenuChoice.ADD_USER:
                    raw = {
                        "user_id": input("User ID: "),
                        "name": input("Name: "),
                    }
                    user = User.model_validate(raw)
                    library.add_user(user)
                    print(f"User added: {user}")

                case MenuChoice.BORROW_BOOK:
                    user_id = input("User ID: ")
                    isbn = input("ISBN: ")
                    book = library.borrow_book(user_id, isbn)
                    print(f"Borrowed: {book.title}")

                case MenuChoice.RETURN_BOOK:
                    user_id = input("User ID: ")
                    isbn = input("ISBN: ")
                    book = library.return_book(user_id, isbn)
                    print(f"Returned: {book.title}")

                case MenuChoice.SHOW_AVAILABLE_BOOKS:
                    show_books(library.list_available_books())

                case MenuChoice.SEARCH_BOOKS:
                    keyword = input("Title or author: ")
                    show_books(library.search_books(keyword))

                case MenuChoice.SAVE_AND_EXIT:
                    save()
                    print("Data saved. Goodbye!")
                    break

                case _:
                    print("Invalid choice, try again.")

        except ValidationError as error:
            print("Invalid input:")
            print(error)
        except (BookNotFoundError, UserNotFoundError) as error:
            print(f"Not found: {error}")
        except BorrowLimitExceededError as error:
            print(f"Return a book before borrowing another: {error}")
        except LibraryError as error:
            print(f"Error: {error}")
        except (OSError, SerializationError, UnicodeError) as error:
            print(f"Could not save library data: {error}")
