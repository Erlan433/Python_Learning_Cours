import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

import click
from flask import current_app, g
from flask.cli import with_appcontext


DEFAULT_TAGS = ('Python', 'Flask', 'SQLite', 'Web')


def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(
            current_app.config['DATABASE'],
            detect_types=sqlite3.PARSE_DECLTYPES,
        )
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    with current_app.open_resource('schema.sql') as f:
        db.executescript(f.read().decode('utf8'))
    add_default_tags(db)


def add_default_tags(db):
    with db:
        db.executemany(
            'INSERT INTO tags (title)'
            ' SELECT ? WHERE NOT EXISTS (SELECT 1 FROM tags WHERE title = ?)',
            [(title, title) for title in DEFAULT_TAGS]
        )


@click.command('init-db')
@with_appcontext
def init_db_command():
    """Очистить данные и создать таблицы заново."""
    init_db()
    click.echo('Initialized the database.')


@click.command('add-tags')
@with_appcontext
def add_tags_command():
    """Добавить недостающие готовые теги."""
    path = Path(current_app.config['DATABASE'])
    if not path.is_file():
        raise click.ClickException(f'Файл базы не найден: {path}')
    add_default_tags(get_db())
    click.echo('Список готовых тегов заполнен.')


@click.command('add-likes')
@with_appcontext
def add_likes_command():
    """Сделать резервную копию и добавить таблицу лайков."""
    path = Path(current_app.config['DATABASE'])
    if not path.is_file():
        raise click.ClickException(f'Файл базы не найден: {path}')

    db = get_db()
    tables = {
        row['name']
        for row in db.execute("SELECT name FROM sqlite_master WHERE type = 'table'")
    }
    if not {'user', 'post', 'tags', 'post_tags'} <= tables:
        raise click.ClickException('В выбранной базе нет всех таблиц Flaskr.')
    if 'likes' in tables:
        click.echo('Таблица likes уже существует.')
        return

    timestamp = datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    backup = path.with_name(f'{path.stem}.before-add-likes-{timestamp}{path.suffix}')
    with backup.open('xb'):
        pass
    try:
        with closing(sqlite3.connect(backup)) as saved:
            db.backup(saved)
            if saved.execute('PRAGMA integrity_check').fetchone() != ('ok',):
                raise sqlite3.DatabaseError('Резервная копия не прошла проверку целостности.')
    except (OSError, sqlite3.Error) as error:
        backup.unlink()
        raise click.ClickException(f'Не удалось создать резервную копию: {error}') from error
    click.echo(f'Резервная копия: {backup}')

    with db:
        db.execute(
            'CREATE TABLE IF NOT EXISTS likes ('
            ' post_id INTEGER NOT NULL REFERENCES post (id),'
            ' user_id INTEGER NOT NULL REFERENCES user (id),'
            ' PRIMARY KEY (post_id, user_id)'
            ')'
        )
    click.echo('Таблица likes готова.')


sqlite3.register_converter(
    'timestamp', lambda v: datetime.fromisoformat(v.decode())
)


def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
    app.cli.add_command(add_likes_command)
    app.cli.add_command(add_tags_command)
