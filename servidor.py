# servidor.py
from flask import Flask, request, jsonify, make_response
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
from contextlib import closing

DB_PATH = "app.db"
app = Flask(__name__) # Here we are creating an application object (an instance of the Flask class).
# __name__ is a special Python variable → it’s the name of the current module. In this case, the name would be "servidor"

# This object (app) is the WSGI (Web Server Gateway Interface) application.
# It’s a Python standard (a spec) that defines how a web server (like Gunicorn, uWSGI, Waitress) talks to our Python web app.

# it knows how to:
# Receive HTTP requests from a server.
# Match them to your defined routes (@app.get, @app.post, etc.).
# Run the Python function you wrote for that route.
# Return the response.

# ---------- DB ----------
def get_conn():
    conn = sqlite3.connect(DB_PATH)  # opens a connection to the database file (e.g., app.db). If it doesn’t exist, SQLite will create it.
    conn.row_factory = sqlite3.Row # makes query results behave like dictionaries, so we can do row["usuario"] instead of only row[1].
    conn.execute("PRAGMA foreign_keys = ON;")  # tells SQLite to actually enforce foreign key constraints. Not really relevant if we only have one table.
    return conn

def init_db():
    with closing(get_conn()) as conn:  # opens the DB connection and makes sure it’s closed automatically when done.
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS usuarios (
          id            INTEGER PRIMARY KEY AUTOINCREMENT,
          usuario       TEXT NOT NULL UNIQUE,
          password_hash TEXT NOT NULL,
          created_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        """) # runs a block of SQL commands. Here it creates the usuarios table if it doesn’t already exist.
        conn.commit() # saves the changes to the file.

# ---------- domain helpers ----------
def crear_usuario(usuario: str, password_plano: str):
    u = (usuario or "").strip()
    p = (password_plano or "").strip()
    if len(u) < 3:
        return False, "El usuario debe tener al menos 3 caracteres."
    if len(p) < 4:
        return False, "La contraseña debe tener al menos 4 caracteres."
    password_hash = generate_password_hash(p)
    try:
        with closing(get_conn()) as conn:
            conn.execute(
                "INSERT INTO usuarios (usuario, password_hash) VALUES (?, ?)",
                (u, password_hash)
            )
            conn.commit()
        return True, None
    except sqlite3.IntegrityError:
        return False, "El usuario ya existe."

def credenciales_validas(usuario: str, password_plano: str) -> bool:
    with closing(get_conn()) as conn:
        row = conn.execute(
            "SELECT password_hash FROM usuarios WHERE usuario = ?",
            (usuario,)
        ).fetchone()
    if not row:
        return False
    return check_password_hash(row["password_hash"], (password_plano or ""))

def _pedir_basic_auth():
    resp = make_response(jsonify({"error": "Autenticación requerida."}), 401)
    resp.headers["WWW-Authenticate"] = 'Basic realm="Login requerido"'
    return resp

# ---------- endpoints ----------
@app.post("/registro")
def registro():
    data = request.get_json(silent=True) or {}
    usuario = data.get("usuario")
    contrasenia = data.get("contraseña")
    if not usuario or not contrasenia:
        return jsonify({"error": "Faltan campos: usuario y/o contraseña."}), 400
    ok, err = crear_usuario(usuario, contrasenia)
    if not ok:
        return jsonify({"error": err}), 409
    return jsonify({"mensaje": "Usuario registrado."}), 201

@app.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    usuario = data.get("usuario")
    contrasenia = data.get("contraseña")
    if not usuario or not contrasenia:
        return jsonify({"error": "Faltan campos: usuario y/o contraseña."}), 400
    if credenciales_validas(usuario, contrasenia):
        return jsonify({"mensaje": "Login exitoso."}), 200
    return jsonify({"error": "Credenciales inválidas."}), 401

@app.get("/tareas")
def tareas():
    auth = request.authorization
    if not auth or not auth.username or not auth.password:
        return _pedir_basic_auth()
    if not credenciales_validas(auth.username, auth.password):
        return _pedir_basic_auth()
    html = f"""<!doctype html>
    <html lang="es"><head><meta charset="utf-8"/><title>Bienvenido</title>
    <style>body{{font-family:system-ui,Arial;padding:2rem}}.card{{max-width:520px;border:1px solid #ddd;border-radius:12px;padding:1.5rem}}</style>
    </head><body><div class="card"><h1>¡Hola, {auth.username}!</h1>
    <p>Bienvenido/a al sistema de gestión de tareas.</p></div></body></html>"""
    resp = make_response(html, 200)
    resp.headers["Content-Type"] = "text/html; charset=utf-8"
    return resp

# ---------- main ----------
if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=5000, debug=True)
