# app.py
from flask import Flask, make_response, redirect, request, url_for

app = Flask(__name__)

books = [
    {"id": 1, "title": "Dune"},
    {"id": 2, "title": "Neuromancer"},
]


@app.get("/books")
def list_books():
    return books


@app.post("/books")
def create_book():
    book = {"id": len(books) + 1, "title": request.get_json()["title"]}
    books.append(book)
    return book, 201, {"Location": url_for("get_book", book_id=book["id"])}


@app.get("/books/<int:book_id>")
def get_book(book_id):
    return books[book_id - 1]


@app.get("/latest")
def latest():
    return redirect(url_for("get_book", book_id=len(books)))


@app.get("/books.csv")
def books_csv():
    lines = ["id,title"] + [f"{book['id']},{book['title']}" for book in books]
    response = make_response("\n".join(lines) + "\n")
    response.headers["Content-Type"] = "text/csv"
    return response
