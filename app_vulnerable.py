"""
app_vulnerable.py — INTENTIONALLY VULNERABLE Flask App
Educational purposes only. Do NOT deploy in any real environment.

Vulnerabilities:
  1. SQL Injection  — /login
  2. IDOR           — /user
  3. Reflected XSS  — /search
"""
import sqlite3
from flask import Flask, request, g

app = Flask(__name__)
DATABASE = "users.db"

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
    return """<h1>AppSec Lab — Vulnerable App</h1><ul>
      <li><a href="/login">/login</a> — SQL Injection</li>
      <li><a href="/user?id=1">/user?id=1</a> — IDOR</li>
      <li><a href="/search?q=hello">/search?q=hello</a> — Reflected XSS</li></ul>"""

# VULN 1: SQL Injection
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
        user = get_db().execute(query).fetchone()
        if user:
            return f"<h2>Logged in as: {user['username']} (role: {user['role']})</h2>"
        return "<h2>Invalid credentials</h2>"
    return """<h2>Login — SQL Injection Demo</h2>
    <form method='POST'>
      Username: <input name='username'><br><br>
      Password: <input name='password' type='password'><br><br>
      <input type='submit' value='Login'>
    </form>
    <p><b>Try:</b> username = <code>' OR '1'='1</code> / password = anything</p>"""

# VULN 2: IDOR
@app.route("/user")
def user_profile():
    user_id = request.args.get("id", "")
    user = get_db().execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    if user:
        return f"""<h2>User Profile — IDOR Demo</h2>
        <p>ID: {user['id']}</p><p>Username: {user['username']}</p>
        <p>Email: {user['email']}</p><p>Role: {user['role']}</p>
        <p><b>Try:</b> change ?id= to 1, 2, or 3</p>"""
    return "<h2>User not found</h2>"

# VULN 3: Reflected XSS
@app.route("/search")
def search():
    query = request.args.get("q", "")
    return f"""<h2>Search — Reflected XSS Demo</h2>
    <p>Results for: {query}</p>
    <form><input name='q' value='{query}'><input type='submit' value='Search'></form>
    <p><b>Try:</b> <code>?q=&lt;script&gt;alert('XSS')&lt;/script&gt;</code></p>"""

if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
