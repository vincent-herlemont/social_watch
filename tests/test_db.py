import sqlite3

from db import init_db, insert_post


SAMPLE_POST = {
    "tweet_id": "123456789",
    "feed_source": "for_you",
    "author_handle": "@testuser",
    "author_name": "Test User",
    "text": "This is a test tweet about AI",
    "summary": "Test tweet about AI topic",
    "categories": '["AI", "LLM"]',
    "timestamp": "2026-02-10T12:00:00Z",
    "likes": 42,
    "reposts": 10,
    "replies": 5,
    "media_urls": "[]",
    "scraped_at": "2026-02-10T12:01:00Z",
}


def test_init_db_creates_table():
    conn = sqlite3.connect(":memory:")
    init_db(conn)
    cursor = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='posts'"
    )
    assert cursor.fetchone() is not None
    conn.close()


def test_insert_post_success():
    conn = sqlite3.connect(":memory:")
    init_db(conn)
    count = insert_post(conn, SAMPLE_POST)
    assert count == 1
    cursor = conn.execute("SELECT tweet_id, author_handle, text FROM posts")
    row = cursor.fetchone()
    assert row == ("123456789", "@testuser", "This is a test tweet about AI")
    conn.close()


def test_insert_post_deduplication():
    conn = sqlite3.connect(":memory:")
    init_db(conn)
    insert_post(conn, SAMPLE_POST)
    count = insert_post(conn, SAMPLE_POST)
    assert count == 0
    cursor = conn.execute("SELECT COUNT(*) FROM posts")
    assert cursor.fetchone()[0] == 1
    conn.close()


def test_insert_post_returns_count():
    conn = sqlite3.connect(":memory:")
    init_db(conn)
    count1 = insert_post(conn, SAMPLE_POST)
    assert count1 == 1
    count2 = insert_post(conn, SAMPLE_POST)
    assert count2 == 0
    different_post = {**SAMPLE_POST, "tweet_id": "987654321"}
    count3 = insert_post(conn, different_post)
    assert count3 == 1
    conn.close()
