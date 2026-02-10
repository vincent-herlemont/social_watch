import sqlite3

from config import DB_PATH


def init_db(conn=None):
    if conn is None:
        conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tweet_id TEXT UNIQUE,
            feed_source TEXT,
            author_handle TEXT,
            author_name TEXT,
            text TEXT,
            summary TEXT,
            categories TEXT,
            timestamp TEXT,
            likes INTEGER,
            reposts INTEGER,
            replies INTEGER,
            media_urls TEXT,
            scraped_at TEXT
        )
    """)
    conn.commit()
    return conn


def insert_post(conn, post):
    cursor = conn.execute(
        """
        INSERT OR IGNORE INTO posts
            (tweet_id, feed_source, author_handle, author_name, text,
             summary, categories, timestamp, likes, reposts, replies,
             media_urls, scraped_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            post["tweet_id"],
            post["feed_source"],
            post["author_handle"],
            post["author_name"],
            post["text"],
            post["summary"],
            post["categories"],
            post["timestamp"],
            post["likes"],
            post["reposts"],
            post["replies"],
            post["media_urls"],
            post["scraped_at"],
        ),
    )
    conn.commit()
    return cursor.rowcount
