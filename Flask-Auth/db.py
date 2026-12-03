import os
from contextlib import closing
from getpass import getpass

import pymysql
from werkzeug.security import generate_password_hash


USERNAME_MAX_LENGTH = 64


class Database:
    def connect(self):
        return pymysql.connect(
            host=os.environ.get("BLOG_DB_HOST", "127.0.0.1"),
            port=int(os.environ.get("BLOG_DB_PORT", "3306")),
            user=os.environ["BLOG_DB_USER"],
            password=os.environ["BLOG_DB_PASSWORD"],
            database=os.environ.get("BLOG_DB_NAME", "flask_auth"),
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor,
            connect_timeout=3,
            read_timeout=5,
            write_timeout=5,
        )

    def get_user(self, username):
        with closing(self.connect()) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT id, user_name, user_password FROM users WHERE user_name = %s",
                    (username,),
                )
                return cursor.fetchone()

    def create_user(self, username, password):
        password_hash = generate_password_hash(password)
        with closing(self.connect()) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO users (user_name, user_password) VALUES (%s, %s)",
                    (username, password_hash),
                )
            connection.commit()

    add_user = create_user


if __name__ == "__main__":
    username = input("Имя тестового пользователя: ").strip()
    if not 1 <= len(username) <= USERNAME_MAX_LENGTH:
        raise SystemExit(f"Введите имя длиной от 1 до {USERNAME_MAX_LENGTH} символов.")

    password = getpass("Пароль: ")
    if not password.strip() or password != getpass("Повторите пароль: "):
        raise SystemExit("Пароль пуст или пароли не совпадают.")

    try:
        Database().create_user(username, password)
    except (pymysql.MySQLError, KeyError, ValueError) as error:
        raise SystemExit(f"Не удалось добавить пользователя: {error}") from None

    print("Тестовый пользователь добавлен.")
