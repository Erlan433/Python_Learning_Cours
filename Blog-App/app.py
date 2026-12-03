import os

from flask import Flask, redirect, render_template, request, session, url_for
from pymysql import MySQLError
from pymysql.constants import ER
from pymysql.err import IntegrityError
from werkzeug.security import check_password_hash

from db import Database, USERNAME_MAX_LENGTH

app = Flask(__name__)
app.secret_key = os.environ.get("BLOG_SECRET_KEY")
if not app.secret_key:
    raise RuntimeError("Задайте переменную окружения BLOG_SECRET_KEY.")

database = Database()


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

        try:
            user = database.get_user(username)
        except (MySQLError, KeyError, ValueError):
            app.logger.exception("Не удалось получить пользователя из MySQL.")
            return render_template("index.html", error="База данных недоступна. Попробуйте позже."), 503

        if user is None or not check_password_hash(user["user_password"], password):
            return render_template("index.html", error="Неверное имя пользователя или пароль."), 400

        session.clear()
        session["username"] = user["user_name"]
        return redirect(url_for("login"), code=303)

    username = session.get("username")
    if not username:
        return redirect(url_for("home"))

    return render_template("login.html", username=username)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("registr.html")

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    if not username or not password.strip():
        return render_template("registr.html", error="Введите имя пользователя и пароль."), 400

    if len(username) > USERNAME_MAX_LENGTH:
        error = f"Имя пользователя должно содержать не более {USERNAME_MAX_LENGTH} символов."
        return render_template("registr.html", error=error), 400

    try:
        database.create_user(username, password)
    except (MySQLError, KeyError, ValueError) as error:
        if isinstance(error, IntegrityError) and error.args[:1] == (ER.DUP_ENTRY,):
            return render_template("registr.html", error="Это имя пользователя уже занято."), 409

        app.logger.exception("Не удалось сохранить пользователя в MySQL.")
        return render_template("registr.html", error="База данных недоступна. Попробуйте позже."), 503

    session.clear()
    session["username"] = username
    return redirect(url_for("profile"), code=303)


@app.route("/profile")
def profile():
    username = session.get("username")
    if not username:
        return redirect(url_for("home"))

    return render_template("profile.html", username=username)
