import os

from flask import Flask, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get("BLOG_SECRET_KEY")
if not app.secret_key:
    raise RuntimeError("Задайте переменную окружения BLOG_SECRET_KEY.")

users = {}
for username, env_name in {"alice": "BLOG_ALICE_PASSWORD", "bob": "BLOG_BOB_PASSWORD"}.items():
    password = os.environ.get(env_name)
    if not password or not password.strip():
        raise RuntimeError(f"Задайте непустую переменную окружения {env_name}.")
    users[username] = generate_password_hash(password)
del password


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password.strip():
            return render_template("index.html", error="Введите имя пользователя и пароль."), 400

        password_hash = users.get(username)
        if password_hash is None or not check_password_hash(password_hash, password):
            return render_template("index.html", error="Неверное имя пользователя или пароль."), 400

        session.clear()
        session["username"] = username
        return redirect(url_for("login"), code=303)

    username = session.get("username")
    if username not in users:
        return redirect(url_for("home"))

    return render_template("login.html", username=username)
