# פרויקט זוגות: מערכת לניהול ספרייה, גרסה 2 (עם Pydantic)

## מה בונים

תוכנית בשורת הפקודה לניהול ספרייה: מוסיפים ספרים ומשתמשות, משאילים ומחזירים, מחפשים
ספר, ושומרים הכול לקובץ JSON. בגרסה הזו **כל קלט נבדק**, גם מהמקלדת וגם מהקובץ, והתוכנית
לא קורסת בגלל קלט שגוי.

בפרויקט מתרגלים את מה שנלמד במצגת "היכרות עם Pydantic":

- המחלקה `BaseModel`, השדות שלה, ברירות מחדל ו-`ClassVar`
- אילוצים עם `Field` ו-`Annotated`, וערכים מותרים עם `Literal`
- הדקורטור `field_validator` לניקוי ובדיקה של שדה
- ההגדרה `validate_assignment=True` ב-`ConfigDict`
- טיפול ב-`ValidationError` עם `try` ו-`except`
- שמירה וטעינה עם `model_dump_json` ו-`model_validate_json`

## העיקרון: מה בודק המודל ומה בודקת הספרייה

| שאלה | מי עונה | דוגמה |
|---|---|---|
| האם הנתון עצמו תקין? | מודל Pydantic | מספר עמודים חיובי, ISBN של 13 ספרות |
| האם הפעולה מותרת עכשיו? | המחלקה `Library` | ספר מושאל לא יושאל שוב |

כלל כמו "אסור להשאיל ספר מושאל" תלוי במצב של כל הספרייה, ולכן הוא לא שייך לוולידטור של
שדה. אימות נתונים לא קובע מי רשאית להשאיל ספר.

## הכנת הפרויקט

כמו במצגת, עם `uv`:

```bash
uv init library_project
cd library_project
uv add pydantic
mkdir library_app
touch library_app/__init__.py library_app/models.py library_app/library.py
touch library_app/storage.py library_app/main.py
```

הרצה, מתוך התיקייה `library_project`:

```bash
uv run python -m library_app.main
```

| קובץ | אחריות אחת |
|---|---|
| `models.py` | איך נראים ספר ומשתמשת, ומה נחשב קלט תקין |
| `library.py` | כללי הספרייה: הוספה, השאלה, החזרה, חיפוש |
| `storage.py` | שמירה וטעינה של קובץ ה-JSON |
| `main.py` | התפריט: קורא קלט, קורא לספרייה, מדפיס |

## שלב 1: מודלי הנתונים (`models.py`)

### הספר

| שדה | טיפוס | כלל | הכלי |
|---|---|---|---|
| `isbn` | `str` | בדיוק 13 ספרות, אחרי הסרת רווחים בקצוות | `field_validator` |
| `title` | `str` | לא ריק, אחרי הסרת רווחים בקצוות | `field_validator` |
| `author` | `str` | לא ריק, אחרי הסרת רווחים בקצוות | `field_validator` |
| `pages` | `int` | גדול מאפס | `Annotated` עם `Field(gt=0)` |
| `category` | אחד מ-`fiction`, `science`, `history` | אין ערך אחר | `Literal` |
| `is_available` | `bool` | ברירת מחדל `True` | ברירת מחדל |

### המשתמשת

| שדה | טיפוס | כלל |
|---|---|---|
| `user_id` | `str` | לא ריק, אחרי הסרת רווחים |
| `name` | `str` | לא ריק, אחרי הסרת רווחים |
| `borrowed_isbns` | `list[str]` | ברירת מחדל: רשימה ריקה |
| `MAX_BOOKS` | `ClassVar[int]` | שווה 3. משתנה של המחלקה, לא שדה |

בשני המודלים מפעילים `validate_assignment=True`, כדי שגם `book.is_available = ...` ייבדק.

כשוולידטור מזהה ערך לא תקין, הוא זורק `ValueError` עם הסבר. Pydantic אוספת את השגיאה
לתוך ה-`ValidationError` של המודל, יחד עם שאר השגיאות.

### השלד

```python
from typing import Annotated, ClassVar, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


def clean_text(value: str) -> str:
    """Strip spaces at both ends; raise ValueError if nothing is left."""
    ...


class Book(BaseModel):
    model_config = ConfigDict(validate_assignment=True)

    isbn: str
    title: str
    author: str
    pages: ...       # positive integer
    category: ...    # "fiction", "science" or "history"
    is_available: bool = True

    @field_validator("title", "author")
    @classmethod
    def check_text(cls, value: str) -> str: ...

    @field_validator("isbn")
    @classmethod
    def check_isbn(cls, value: str) -> str: ...

    def __str__(self) -> str: ...


class User(BaseModel):
    model_config = ConfigDict(validate_assignment=True)

    MAX_BOOKS: ClassVar[int] = 3

    user_id: str
    name: str
    borrowed_isbns: list[str] = []

    @field_validator("user_id", "name")
    @classmethod
    def check_text(cls, value: str) -> str: ...

    def __str__(self) -> str: ...


class LibraryData(BaseModel):
    books: list[Book]
    users: list[User]
```

בדיקה לשלב: הקוד הבא צריך להדפיס את השורה שמתחתיו.

```python
book = Book.model_validate({"isbn": " 9780132350884 ", "title": "  Clean Code  ",
                            "author": "Robert Martin", "pages": "464", "category": "science"})
print(book)
```

```text
Clean Code by Robert Martin (9780132350884) - available
```

## שלב 2: כללי הספרייה (`library.py`)

מגדירים חריגה אחת לכל הפרות הכללים:

```python
class LibraryError(Exception):
    """A library rule was broken, for example a book that is already borrowed."""
```

המחלקה `Library` מקבלת `LibraryData` בבנאי ושומרת אותו ב-`self.data`. **היא לא מדפיסה ולא
קוראת `input()`**: היא מחזירה ערך או זורקת `LibraryError`. ההדפסה שייכת ל-`main.py`.

| מתודה | מחזירה | זורקת `LibraryError` כאשר |
|---|---|---|
| `add_book(book: Book)` | `None` | כבר יש ספר עם אותו ISBN |
| `add_user(user: User)` | `None` | כבר יש משתמשת עם אותו `user_id` |
| `find_book(isbn: str)` | `Book` | אין ספר כזה |
| `find_user(user_id: str)` | `User` | אין משתמשת כזו |
| `borrow_book(user_id: str, isbn: str)` | `Book` | הספר מושאל, או שלמשתמשת כבר `MAX_BOOKS` ספרים |
| `return_book(user_id: str, isbn: str)` | `Book` | המשתמשת לא שאלה את הספר |
| `list_available_books()` | `list[Book]` | אף פעם |
| `search_books(keyword: str)` | `list[Book]` | מילת החיפוש ריקה |

החיפוש לא תלוי באותיות גדולות וקטנות, ובודק גם את הכותרת וגם את שם המחבר.

## שלב 3: שמירה וטעינה (`storage.py`)

```python
def load_data(filename: str) -> LibraryData: ...
def save_data(data: LibraryData, filename: str) -> None: ...
```

- כשהקובץ לא קיים, `load_data` מחזירה ספרייה ריקה: `LibraryData(books=[], users=[])`.
- כשהקובץ פגום, או שיש בו נתון שמפר כלל, `load_data` לא תופסת את ה-`ValidationError`.
  ההחלטה מה לעשות שייכת ל-`main.py`.
- הפונקציה `save_data` כותבת עם `model_dump_json(indent=2)`.

## שלב 4: התפריט (`main.py`)

```text
===== Library Menu =====
1. Add book
2. Add user
3. Borrow book
4. Return book
5. Show available books
6. Search books
7. Save and exit
========================
```

1. בהתחלה טוענים את `library.json`. אם הוא פגום, מדפיסים הודעה ואת השגיאה, ויוצאים **בלי
   לשמור**, כדי לא לדרוס את הקובץ.
2. בהוספת ספר או משתמשת, קוראים את כל השדות מ-`input()` לתוך מילון, ויוצרים את המודל עם
   `model_validate`. את ההמרה מ-`"464"` למספר עושה Pydantic.
3. כל פעולה עטופה ב-`try`, עם `except ValidationError` ועם `except LibraryError`. קלט שגוי
   מדפיס הודעה, והתפריט ממשיך.
4. בבחירה 7 שומרים ויוצאים.

### פלט נדרש

כך נראית הרצה בטרמינל. התפריט מודפס לפני כל בחירה, והושמט כאן.

```text
Enter choice: 1
ISBN (13 digits): 9780132350884
Title:   Clean Code
Author: Robert Martin
Pages: 464
Category (fiction/science/history): science
Book added: Clean Code by Robert Martin (9780132350884) - available

Enter choice: 1
ISBN (13 digits): 978-013
Title:
Author: Someone
Pages: many
Category (fiction/science/history): cooking
Invalid input:
4 validation errors for Book
isbn
  Value error, must be exactly 13 digits [type=value_error, input_value='978-013', input_type=str]
    For further information visit https://errors.pydantic.dev/2.14/v/value_error
title
  Value error, must not be empty [type=value_error, input_value='', input_type=str]
    For further information visit https://errors.pydantic.dev/2.14/v/value_error
pages
  Input should be a valid integer, unable to parse string as an integer [type=int_parsing, input_value='many', input_type=str]
    For further information visit https://errors.pydantic.dev/2.14/v/int_parsing
category
  Input should be 'fiction', 'science' or 'history' [type=literal_error, input_value='cooking', input_type=str]
    For further information visit https://errors.pydantic.dev/2.14/v/literal_error

Enter choice: 2
User ID: u1
Name: Dana
User added: Dana (ID: u1) - borrowed: []

Enter choice: 3
User ID: u1
ISBN: 9780132350884
Borrowed: Clean Code

Enter choice: 3
User ID: u1
ISBN: 9780132350884
Error: 'Clean Code' is already borrowed

Enter choice: 6
Title or author: martin
Clean Code by Robert Martin (9780132350884) - borrowed

Enter choice: 7
Data saved. Goodbye!
```

## שאלות תיאורטיות

ענו בכתב, בשניים או שלושה משפטים לכל שאלה, ונמקו לפי המצגת.

1. בפונקציה רגילה, `describe_pages("many")` רצה למרות הסימון `pages: int`. למה אותו ערך
   בשדה `pages` של `Book` נכשל? מי בודק, ומתי?
2. התפריט מעביר את המחרוזת `"464"` מ-`input()`. מה יהיה הערך ומה הטיפוס בשדה `pages`?
   ומה יקרה עם `"many"`?
3. ברירת המחדל של `borrowed_isbns` היא `[]`. האם כל המשתמשות חולקות את אותה רשימה?
4. למה `MAX_BOOKS` מוגדר עם `ClassVar[int]`? מה יקרה אם נכתוב `MAX_BOOKS = 3` בלי טיפוס?
5. נניח שהכותרת מוגדרת כ-`Annotated[str, Field(min_length=1)]`, ומתחתיה הוולידטור
   `strip_title` מהמצגת. האם הכותרת `"   "` תיכשל? למה?
6. עם `validate_assignment=True`: מה יקרה ב-`book.is_available = "maybe"`? ומה יקרה
   ב-`user.borrowed_isbns.append(123)`?
7. למה הכלל "ספר מושאל לא יושאל שוב" נמצא ב-`Library` ולא ב-`field_validator`?
8. מה יקרה בטעינה, אם בקובץ ה-JSON כתוב `"pages": -5`? ואם הקובץ אינו JSON תקין?

## עבודה בזוגות ב-Git

- אחת יוצרת את ה-repo ומזמינה את השנייה.
- כל אחת עובדת על ענף משלה, למשל `models` ו-`library`. חלוקה טבעית: אחת כותבת את
  `models.py` ואת `storage.py`, השנייה את `library.py` ואת `main.py`.
- קומיטים קטנים ותכופים, עם הודעה שמתארת מה השתנה:
  - כן: `Add Book model with ISBN validation`
  - לא: `fix stuff`, `update`
- מאחדים ענפים עם Pull Request, או עם merge רגיל כשהזמן קצר.

## מה מגישים

- הקוד, בארבעת הקבצים
- קובץ `library.json` עם נתונים שנשמרו
- קובץ `README.md`: מה מומש, מי בצוות ומה התפקיד של כל אחת, ואיך מריצים
- תשובות לשאלות התיאורטיות

## קריטריונים

- כל כללי הטבלאות בשלבים 1 ו-2 מתקיימים
- קלט שגוי לא מקריס את התוכנית
- הנתונים נשמרים ונטענים מחדש בהרצה הבאה
- כל קובץ אחראי לדבר אחד
- שתי השותפות עשו קומיטים
- תשובות מנומקות לשאלות

## בונוס

ייצוא הספרים לקובץ CSV. האם מספיק קובץ CSV אחד לספרים ולמשתמשות? חשבו למה.
