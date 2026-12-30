import sqlite3

DB_NAME = "students.db"


def create_database():
    conn = sqlite3.connect(DB_NAME)

    conn.execute(
        "CREATE TABLE IF NOT EXISTS Students("
        "id INTEGER PRIMARY KEY AUTOINCREMENT,"
        "name TEXT NOT NULL,"
        "grade INTEGER NOT NULL"
        ")"
    )

    conn.commit()
    conn.close()
    print("DB Created")


def save_student(name, grade):
    conn = sqlite3.connect(DB_NAME)
    conn.execute("INSERT INTO Students(name, grade) VALUES(?,?)", (name, grade))

    conn.commit()
    conn.close()


def get_students():
    conn = sqlite3.connect(DB_NAME)
    students = conn.execute("SELECT * FROM Students").fetchall()
    conn.close()

    return students
