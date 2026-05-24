"""
app_fixed.py — PATCHED VERSION
Fixes:
  1. SQL Injection  — Parameterised queries
  2. IDOR           — Session-based authorisation
  3. Reflected XSS  — markupsafe.escape output encoding
"""
import sqlite3, secrets
from flask import Flask, request, g, session
from markupsafe import escape

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)
DATABASE = "users_fixed.db"

def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, "_database", None)
    if db is not None:
        db.close()

def init_db():
    with app.app_context():
        db = get_db()
        db.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY, username TEXT,
            password TEXT, email TEXT, role TEXT)""")
        db.execute("INSERT OR IGNORE INTO users VALUES (1,'admin','supersecret','admin@corp.com','admin')")
        db.execute("INSERT OR IGNORE INTO users VALUES (2,'alice','password123','alice@corp.com','user')")
        db.execute("INSERT OR IGNORE INTO users VALUES (3,'bob','letmein','bob@corp.com','user')")
        db.commit()

@app.route("/")
def index():
    return """<h1>AppSec Lab — Fixed App</h1><ul>
      <li><a href="/login">/login</a> — SQL Injection FIXED</li>
      <li><a href="/user?id=1">/user?id=1</a> — IDOR FIXED</li>
      <li><a href="/search?q=hello">/search?q=hello</a> — XSS FIXED</li></ul>"""

# FIX 1: Parameterised query
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        user = get_db().execute(
            "SELECT * FROM users WHERE username=? AND password=?", (username, password)
        ).fetchone()
        if user:
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return f"<h2>Logged in as: {escape(user['username'])} (role: {escape(user['role'])})</h2><a href='/logout'>Logout</a>"
        return "<h2>Invalid credentials</h2>"
    return """<h2>Login — SQL Injection FIXED</h2>
    <form method='POST'>
      Username: <input name='username'><br><br>
      Password: <input name='password' type='password'><br><br>
      <input type='submit' value='Login'>
    </form>
    <p><b>Fix:</b> Parameterised query — input is data, never code.</p>"""

@app.route("/logout")
def logout():
    session.clear()
    return "<h2>Logged out.</h2><a href='/login'>Login</a>"

# FIX 2: Session auth + ownership check
@app.route("/user")
def user_profile():
    if "user_id" not in session:
        return "<h2>401 — Not authenticated. <a href='/login'>Login first.</a></h2>", 401
    requested_id = request.args.get("id", "")
    db = get_db()
    current_user = db.execute("SELECT * FROM users WHERE id=?", (session["user_id"],)).fetchone()
    if current_user["role"] != "admin" and str(session["user_id"]) != requested_id:
        return "<h2>403 — Forbidden. You can only view your own profile.</h2>", 403
    user = db.execute("SELECT * FROM users WHERE id=?", (requested_id,)).fetchone()
    if user:
        return f"""<h2>User Profile — IDOR FIXED</h2>
        <p>ID: {escape(str(user['id']))}</p>
        <p>Username: {escape(user['username'])}</p>
        <p>Email: {escape(user['email'])}</p>
        <p>Role: {escape(user['role'])}</p>
        <p><b>Fix:</b> Session check + 403 on mismatch.</p>"""
    return "<h2>User not found</h2>", 404

# FIX 3: Output encoding
@app.route("/search")
def search():
    safe_query = escape(request.args.get("q", ""))
    return f"""<h2>Search — XSS FIXED</h2>
    <p>Results for: {safe_query}</p>
    <form><input name='q' value='{safe_query}'><input type='submit' value='Search'></form>
    <p><b>Fix:</b> markupsafe.escape() neutralises all HTML special characters.</p>"""

if __name__ == "__main__":
    init_db()
    app.run(debug=False, port=5001)
