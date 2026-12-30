from flask import Flask, render_template, request

from flask_demo.db import get_students, save_student

app = Flask(__name__)


@app.route("/students")
def students():
    return render_template("students.html", students=get_students())


@app.route("/")
def home():
    return render_template("index.html", name="Alice")


@app.route("/submit", methods=["POST"])
def submit():
    name = request.form.get("student_name")
    grade = request.form.get("grade")

    save_student(name, grade)
    return f"{name} got {grade}"


@app.route("/api/students")
def api_students():

    students = get_students()

    result = [{"id": s[0], "name": s[1], "grade": s[2]} for s in students]
    return {"students": result}


@app.route("/user/<name>")
def greet(name):
    return f"Hello, {name}!"


@app.route("/about")
def about():
    return "About Page"


@app.route("/contact")
def contact():
    return "Contact Us"


if __name__ == "__main__":
    app.run(debug=True)
