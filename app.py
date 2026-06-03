from flask import Flask, render_template, request, redirect, session
import sqlite3
import bcrypt

app = Flask(__name__)
app.secret_key = "studyflow_secret"

# =========================
# DATABASE CLEAN START
# =========================
def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task TEXT,
            user TEXT,
            category TEXT,
            duration INTEGER,
            done INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()

init_db()

# =========================
# HOME
# =========================
@app.route("/")
def home():
    return render_template("login.html")

# =========================
# REGISTER
# =========================
@app.route("/register", methods=["POST"])
def register():
    username = request.form["username"].strip()
    password = request.form["password"].strip()

    if username == "" or password == "":
        return redirect("/")

    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    try:
        c.execute("INSERT INTO users (username, password) VALUES (?, ?)",
                  (username, hashed))
        conn.commit()
    except:
        pass

    conn.close()
    return redirect("/")

# =========================
# LOGIN
# =========================
@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"].strip()
    password = request.form["password"].strip()

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("SELECT password FROM users WHERE username = ?", (username,))
    user = c.fetchone()

    conn.close()

    if user and bcrypt.checkpw(password.encode("utf-8"), user[0]):
        session["user"] = username
        return redirect("/dashboard")

    return redirect("/")

# =========================
# LOGOUT
# =========================
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

# =========================
# DASHBOARD
# =========================
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")

    user = session["user"]

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
        SELECT id, task, category, duration, done
        FROM tasks
        WHERE user = ?
    """, (user,))

    tasks = c.fetchall()
    conn.close()

    return render_template("dashboard.html", user=user, tasks=tasks)

# =========================
# ADD TASK
# =========================
@app.route("/add_task", methods=["POST"])
def add_task():
    if "user" not in session:
        return redirect("/")

    task = request.form["task"]
    category = request.form["category"]
    duration = request.form["duration"]
    user = session["user"]

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("""
        INSERT INTO tasks (task, user, category, duration, done)
        VALUES (?, ?, ?, ?, 0)
    """, (task, user, category, duration))

    conn.commit()
    conn.close()

    return redirect("/dashboard")

# =========================
# DONE
# =========================
@app.route("/done_task/<int:task_id>")
def done_task(task_id):
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("UPDATE tasks SET done = 1 WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()

    return redirect("/dashboard")

# =========================
# DELETE
# =========================
@app.route("/delete_task/<int:task_id>")
def delete_task(task_id):
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()

    return redirect("/dashboard")

# =========================
# RUN
# =========================
if __name__ == "__main__":
    app.run(debug=True)