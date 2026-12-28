import sqlite3

from flask import (
    Blueprint, flash, g, redirect, render_template, request, url_for
)
from werkzeug.exceptions import abort

from flaskr.auth import login_required
from flaskr.db import get_db

bp = Blueprint('blog', __name__)

@bp.route('/')
def index():
    return render_posts()


@bp.route('/user/<username>')
def user_profile(username):
    author = get_db().execute(
        'SELECT id, username FROM user WHERE username = ?', (username,)
    ).fetchone()
    if author is None:
        abort(404)
    return render_posts(author)


def render_posts(author=None):
    db = get_db()
    query = request.args.get('q', '').strip()
    sort = 'old' if request.args.get('sort') == 'old' else 'new'
    direction = 'ASC' if sort == 'old' else 'DESC'
    author_id = author['id'] if author is not None else None
    pattern = query.replace('!', '!!').replace('%', '!%').replace('_', '!_')
    posts = db.execute(
        'SELECT p.id, title, body, created, author_id, username,'
        ' (SELECT COUNT(*) FROM likes WHERE post_id = p.id) AS like_count'
        ' FROM post p JOIN user u ON p.author_id = u.id'
        " WHERE p.title LIKE ? ESCAPE '!' AND (? IS NULL OR p.author_id = ?)"
        f' ORDER BY p.created {direction}, p.id {direction}',
        (f'%{pattern}%', author_id, author_id)
    ).fetchall()

    tags_by_post = {}
    for tag in db.execute(
        'SELECT DISTINCT pt.post_id, t.title FROM post_tags pt'
        ' JOIN tags t ON pt.tag_id = t.id ORDER BY t.title'
    ):
        tags_by_post.setdefault(tag['post_id'], []).append(tag['title'])

    return render_template(
        'blog/index.html', posts=posts, tags_by_post=tags_by_post,
        author=author, query=query, sort=sort
    )

@bp.route('/create', methods=('GET', 'POST'))
@login_required
def create():
    db = get_db()
    tags = db.execute(
        'SELECT MIN(id) AS id, title FROM tags GROUP BY title ORDER BY title'
    ).fetchall()
    selected_tags = set(request.form.getlist('tags'))

    if request.method == 'POST':
        title = request.form.get('title', '')
        error = None

        if not title:
            error = 'Title is required.'

        if error is not None:
            flash(error, 'error')
        else:
            body = request.form['body']
            try:
                new_post = db.execute(
                    'INSERT INTO post (title, body, author_id)'
                    ' VALUES (?, ?, ?)',
                    (title, body, g.user['id'])
                )
                post_id = new_post.lastrowid
                if selected_tags:
                    db.executemany(
                        'INSERT INTO post_tags (post_id, tag_id) VALUES (?, ?)',
                        [
                            (post_id, tag['id']) for tag in tags
                            if str(tag['id']) in selected_tags
                        ]
                    )

                db.commit()
            except sqlite3.Error:
                db.rollback()
                flash("Не удалось сохранить пост", "error")
                return redirect(url_for('blog.create'))

            return redirect(url_for('blog.index'))

    return render_template('blog/create.html', tags=tags, selected_tags=selected_tags)

def get_post(id, check_author=True):
    post = get_db().execute(
        'SELECT p.id, title, body, created, author_id, username'
        ' FROM post p JOIN user u ON p.author_id = u.id'
        ' WHERE p.id = ?',
        (id,)
    ).fetchone()

    if post is None:
        abort(404, f"Post id {id} doesn't exist.")

    if check_author and post['author_id'] != g.user['id']:
        abort(403)

    return post

@bp.route('/<int:id>/update', methods=('GET', 'POST'))
@login_required
def update(id):
    post = get_post(id)

    if request.method == 'POST':
        title = request.form.get('title', '')
        error = None

        if not title:
            error = 'Title is required.'

        if error is not None:
            flash(error, 'error')
        else:
            body = request.form['body']
            db = get_db()
            db.execute(
                'UPDATE post SET title = ?, body = ?'
                ' WHERE id = ?',
                (title, body, id)
            )
            db.commit()
            return redirect(url_for('blog.index'))

    return render_template('blog/update.html', post=post)

@bp.route('/<int:id>/delete', methods=('POST',))
@login_required
def delete(id):
    get_post(id)
    db = get_db()
    with db:
        db.execute('DELETE FROM likes WHERE post_id = ?', (id,))
        db.execute('DELETE FROM post_tags WHERE post_id = ?', (id,))
        db.execute('DELETE FROM post WHERE id = ?', (id,))
    return redirect(url_for('blog.index'))


@bp.route('/like/<int:id>', methods=('POST',))
@login_required
def like(id):
    db = get_db()
    with db:
        result = db.execute(
            'INSERT OR IGNORE INTO likes (post_id, user_id)'
            ' SELECT id, ? FROM post WHERE id = ?',
            (g.user['id'], id)
        )
        if result.rowcount == 0:
            get_post(id, check_author=False)
    return redirect(url_for('blog.index'))
