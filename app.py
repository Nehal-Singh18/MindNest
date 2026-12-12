import os
from flask import Flask, flash, request, redirect, render_template,session
from flask_session import Session
from login import apology, login_req
import sqlite3
from werkzeug.security import check_password_hash, generate_password_hash
from google import genai

app = Flask(__name__)
client = genai.Client() if os.environ.get("GEMINI_API_KEY") else None
MODEL = "gemini-3.5-flash"


# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

def get_db():
    conn = sqlite3.connect("users.db")
    conn.row_factory = sqlite3.Row  #lets you access columns by name
    return conn

@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response

@app.route("/", methods=["POST","GET"])
@login_req
def index():
    return render_template("index.html")

@app.route("/login", methods=['POST', 'GET'])
def login():
    session.clear()

    if request.method == "POST":
        conn = get_db()
        cursor = conn.cursor()

        name = request.form.get("name")
        pswd = request.form.get("pswd")
        if not name:
            return apology("must provide username", 400)
        if not pswd:
            return apology("must provide password", 400)

        rows = cursor.execute("SELECT * FROM users WHERE username=?", [name]).fetchall()

        if len(rows) != 1 or not check_password_hash(
            
            rows[0]["password"], request.form.get("pswd")
        ):
            return apology("invalid username and/or password", 400)

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]

        conn.close()
        # Redirect user to home page
        return redirect("/")
    
    else:
        return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/register", methods=["POST", "GET"])
def register():
    if request.method == "POST":
        name = request.form.get("name")
        passw = request.form.get("pswd")
        confp = request.form.get("cpswd")

        if not (name and passw and passw == confp):
            return apology("something's missing or the password doesn't match with confirmation", 400)

        if len(passw) < 8:
            return apology("password must be at least 8 characters", 400)

        hashed = generate_password_hash(passw, method="scrypt", salt_length=16)
        conn = get_db()
        try:
            conn.execute("INSERT INTO users(username, password) VALUES(?, ?)", [name, hashed])
            conn.commit()
        except sqlite3.IntegrityError:
            return apology("Username already exists", 400)
        finally:
            conn.close()

        return redirect("/login")

    return render_template("register.html")


@app.route("/newnotes", methods=["GET", "POST"])
@login_req
def newnotes():
    conn = get_db()

    if request.method == "POST":
        content = request.form.get("content", "").strip()
        if content:
            conn.execute("INSERT INTO notes (user_id, content) VALUES (?, ?)",
                         [session["user_id"], content])
            conn.commit()
        conn.close()
        return redirect("/newnotes")

    rows = conn.execute("SELECT * FROM notes WHERE user_id = ? ORDER BY id DESC",
                        [session["user_id"]]).fetchall()
    conn.close()
    return render_template("notes.html", notes=rows)

@app.route("/delete/<int:note_id>", methods=["POST"])
@login_req
def delete(note_id):
    conn = get_db()
    conn.execute("DELETE FROM notes WHERE id = ? AND user_id = ?",
                 [note_id, session["user_id"]])
    conn.commit()
    conn.close()
    return redirect("/newnotes")

@app.route("/summarise/<int:note_id>", methods=['POST'])
@login_req
def summarize(note_id):
    conn = get_db()
    row = conn.execute("SELECT content FROM notes WHERE id = ? AND user_id = ?",
                       [note_id, session["user_id"]]).fetchone()
    conn.close()

    if row is None:
        return {"error": "Note not found"}, 404

    if client is None:
        return {"error": "AI is off: set GEMINI_API_KEY (see README)."}, 503

    try:
        reply = client.models.generate_content(
            model=MODEL,
            contents="Summarise this study note in 3 short bullet points:\n\n" + row["content"][:5000],
        )
        return {"summary": reply.text}
    except Exception as e:
        print("AI error:", e)  # shows the real reason in your terminal
        return {"error": "AI is unavailable right now. Try again in a bit."}, 500


@app.route("/edit/<int:note_id>", methods=['POST'])
@login_req
def edit(note_id):
    content = request.form.get("content", "").strip()
    if not content:
        flash("A note can't be empty.")
        return redirect("/newnotes")

    conn = get_db()
    try:
        conn.execute("UPDATE notes SET content = ? WHERE id = ? AND user_id = ?",
                     [content, note_id, session["user_id"]])
        conn.commit()
    finally:
        conn.close()

    return redirect("/newnotes")




