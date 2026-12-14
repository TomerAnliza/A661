from pydantic import BaseModel

from library_app.domain.book import Book
from library_app.domain.errors import (
    BookAlreadyBorrowedError,
    BookNotBorrowedError,
    BookNotFoundError,
    BorrowLimitExceededError,
    DuplicateBookError,
    DuplicateUserError,
    EmptySearchError,
    UserNotFoundError,
)
from library_app.domain.user import User


class LibraryData(BaseModel):
    books: list[Book]
    users: list[User]


class Library:
    def __init__(self, data: LibraryData) -> None:
        self.data = data

    def add_book(self, book: Book) -> None:
        for existing in self.data.books:
            if existing == book:
                raise DuplicateBookError(f"a book with ISBN {book.isbn} already exists")
        self.data.books.append(book)

    def add_user(self, user: User) -> None:
        for existing in self.data.users:
            if existing.user_id == user.user_id:
                raise DuplicateUserError(f"a user with ID {user.user_id} already exists")
        self.data.users.append(user)

    def find_book(self, isbn: str) -> Book:
        isbn = isbn.strip()
        for book in self.data.books:
            if book.isbn == isbn:
                return book
        raise BookNotFoundError(f"no book with ISBN {isbn}")

    def find_user(self, user_id: str) -> User:
        user_id = user_id.strip()
        for user in self.data.users:
            if user.user_id == user_id:
                return user
        raise UserNotFoundError(f"no user with ID {user_id}")

    def borrow_book(self, user_id: str, isbn: str) -> Book:
        user = self.find_user(user_id)
        book = self.find_book(isbn)
        if not book.is_available:
            raise BookAlreadyBorrowedError(f"'{book.title}' is already borrowed")
        if len(user.borrowed_isbns) >= User.MAX_BOOKS:
            raise BorrowLimitExceededError(f"{user.name} already has {User.MAX_BOOKS} books")

        book.is_available = False
        user.borrowed_isbns.append(book.isbn)
        return book

    def return_book(self, user_id: str, isbn: str) -> Book:
        user = self.find_user(user_id)
        book = self.find_book(isbn)
        if book.isbn not in user.borrowed_isbns:
            raise BookNotBorrowedError(f"{user.name} did not borrow '{book.title}'")

        book.is_available = True
        user.borrowed_isbns.remove(book.isbn)
        return book

    def list_available_books(self) -> list[Book]:
        return [book for book in self.data.books if book.is_available]

    def search_books(self, keyword: str) -> list[Book]:
        keyword = keyword.strip().lower()
        if not keyword:
            raise EmptySearchError("search keyword must not be empty")
        return [
            book
            for book in self.data.books
            if keyword in book.title.lower() or keyword in book.author.lower()
        ]
