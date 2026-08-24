from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)


def get_db_connection():
    conn = sqlite3.connect("students.db")
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            roll_number TEXT NOT NULL,
            course TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


@app.route("/")
def home():
    search = request.args.get("search", "")

    conn = get_db_connection()

    if search:
        students = conn.execute(
            """
            SELECT * FROM students
            WHERE name LIKE ?
            OR roll_number LIKE ?
            OR course LIKE ?
            """,
            (f"%{search}%", f"%{search}%", f"%{search}%")
        ).fetchall()
    else:
        students = conn.execute(
            "SELECT * FROM students"
        ).fetchall()

    conn.close()

    return render_template(
        "index.html",
        students=students
    )

@app.route("/add", methods=["POST"])
def add_student():
    name = request.form["name"]
    roll_number = request.form["roll_number"]
    course = request.form["course"]

    conn = get_db_connection()
    conn.execute(
        "INSERT INTO students (name, roll_number, course) VALUES (?, ?, ?)",
        (name, roll_number, course)
    )
    conn.commit()
    conn.close()

    return redirect("/")
@app.route("/delete/<int:id>")
def delete_student(id):
    conn = get_db_connection()

    conn.execute(
        "DELETE FROM students WHERE id = ?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect("/")
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_student(id):
    conn = get_db_connection()

    student = conn.execute(
        "SELECT * FROM students WHERE id = ?",
        (id,)
    ).fetchone()

    if request.method == "POST":
        name = request.form["name"]
        roll_number = request.form["roll_number"]
        course = request.form["course"]

        conn.execute(
            """
            UPDATE students
            SET name = ?, roll_number = ?, course = ?
            WHERE id = ?
            """,
            (name, roll_number, course, id)
        )

        conn.commit()
        conn.close()

        return redirect("/")

    conn.close()

    return render_template("edit_student.html", student=student)
if __name__ == "__main__":
    create_table()
    app.run(debug=True)