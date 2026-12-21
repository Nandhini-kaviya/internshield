
import sqlite3

DATABASE = "internshield.db"


def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():

    db = get_db()

    db.execute("""
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            author TEXT NOT NULL,
            title TEXT NOT NULL,
            company TEXT,
            content TEXT NOT NULL,
            category TEXT DEFAULT 'Internship',
            ai_feedback TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    db.execute("""
        CREATE TABLE IF NOT EXISTS comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER NOT NULL,
            author TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(post_id) REFERENCES posts(id)
        )
    """)

    db.execute("""
        CREATE TABLE IF NOT EXISTS likes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id INTEGER NOT NULL,
            user_name TEXT NOT NULL,
            UNIQUE(post_id, user_name),
            FOREIGN KEY(post_id) REFERENCES posts(id)
        )
    """)

    db.commit()
    db.close()


def create_post(author, title, company, content, category, ai_feedback):

    db = get_db()

    cursor = db.execute("""
        INSERT INTO posts
        (author, title, company, content, category, ai_feedback)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (author, title, company, content, category, ai_feedback))

    post_id = cursor.lastrowid

    db.commit()
    db.close()

    return post_id


def get_posts():

    db = get_db()

    posts = db.execute("""
        SELECT posts.*,
        (SELECT COUNT(*) FROM likes
         WHERE likes.post_id = posts.id) AS like_count,
        (SELECT COUNT(*) FROM comments
         WHERE comments.post_id = posts.id) AS comment_count
        FROM posts
        ORDER BY created_at DESC
    """).fetchall()

    db.close()

    return posts


def get_post(post_id):

    db = get_db()

    post = db.execute(
        "SELECT * FROM posts WHERE id = ?",
        (post_id,)
    ).fetchone()

    db.close()

    return post


def add_comment(post_id, author, content):

    db = get_db()

    db.execute("""
        INSERT INTO comments (post_id, author, content)
        VALUES (?, ?, ?)
    """, (post_id, author, content))

    db.commit()
    db.close()


def get_comments(post_id):

    db = get_db()

    comments = db.execute("""
        SELECT * FROM comments
        WHERE post_id = ?
        ORDER BY created_at ASC
    """, (post_id,)).fetchall()

    db.close()

    return comments


def toggle_like(post_id, user_name):

    db = get_db()

    existing = db.execute("""
        SELECT id FROM likes
        WHERE post_id = ? AND user_name = ?
    """, (post_id, user_name)).fetchone()

    if existing:
        db.execute("""
            DELETE FROM likes
            WHERE post_id = ? AND user_name = ?
        """, (post_id, user_name))

    else:
        db.execute("""
            INSERT INTO likes (post_id, user_name)
            VALUES (?, ?)
        """, (post_id, user_name))

    db.commit()
    db.close()
