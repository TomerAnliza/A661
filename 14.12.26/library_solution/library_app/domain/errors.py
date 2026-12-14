"""Business failures shared by library operations and their callers."""


class LibraryError(Exception):
    """Base class for library operation errors."""


class DuplicateBookError(LibraryError):
    """A book with this ISBN already exists."""


class DuplicateUserError(LibraryError):
    """A user with this ID already exists."""


class BookNotFoundError(LibraryError):
    """The requested book does not exist."""


class UserNotFoundError(LibraryError):
    """The requested user does not exist."""


class BookAlreadyBorrowedError(LibraryError):
    """The requested book is already borrowed."""


class BorrowLimitExceededError(LibraryError):
    """The user has reached the borrowing limit."""


class BookNotBorrowedError(LibraryError):
    """The user did not borrow the book being returned."""


class EmptySearchError(LibraryError):
    """The search keyword is empty."""
