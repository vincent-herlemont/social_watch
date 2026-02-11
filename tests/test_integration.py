import json
import sqlite3
from unittest.mock import MagicMock, patch

import pytest

import config
from db import init_db, insert_post


@pytest.fixture
def db_conn():
    """Provide an in-memory SQLite connection with posts table initialized."""
    conn = sqlite3.connect(":memory:")
    init_db(conn)
    yield conn
    conn.close()


@pytest.fixture
def sample_posts():
    """Sample post dicts with all fields required by db.insert_post."""
    return [
        {
            "tweet_id": "integ_001",
            "feed_source": "for_you",
            "author_handle": "@alice",
            "author_name": "Alice",
            "text": "New AI breakthrough in LLM reasoning",
            "summary": "AI LLM reasoning breakthrough news",
            "categories": json.dumps(["AI", "LLM"]),
            "timestamp": "2026-02-10T10:00:00Z",
            "likes": 150,
            "reposts": 30,
            "replies": 12,
            "media_urls": json.dumps([]),
            "scraped_at": "2026-02-10T12:00:00Z",
        },
        {
            "tweet_id": "integ_002",
            "feed_source": "for_you",
            "author_handle": "@bob",
            "author_name": "Bob",
            "text": "GPT advances prompt engineering techniques",
            "summary": "GPT prompt engineering game changer",
            "categories": json.dumps(["GPT", "Prompt Engineering"]),
            "timestamp": "2026-02-10T10:05:00Z",
            "likes": 200,
            "reposts": 50,
            "replies": 20,
            "media_urls": json.dumps(["https://example.com/img.jpg"]),
            "scraped_at": "2026-02-10T12:00:00Z",
        },
    ]


# --- Config Integration Tests ---


class TestConfigIntegration:
    def test_feeds_is_nonempty_list_with_required_keys(self):
        assert isinstance(config.FEEDS, list)
        assert len(config.FEEDS) > 0
        for feed in config.FEEDS:
            assert "name" in feed
            assert "url" in feed

    def test_subjects_is_nonempty_list_of_strings(self):
        assert isinstance(config.SUBJECTS, list)
        assert len(config.SUBJECTS) > 0
        for subject in config.SUBJECTS:
            assert isinstance(subject, str)

    def test_db_path_is_nonempty_string(self):
        assert isinstance(config.DB_PATH, str)
        assert len(config.DB_PATH) > 0


# --- Database Init Integration Tests ---


class TestDatabaseInitIntegration:
    def test_init_db_creates_posts_table(self):
        conn = sqlite3.connect(":memory:")
        init_db(conn)
        cursor = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='posts'"
        )
        assert cursor.fetchone() is not None
        conn.close()

    def test_init_db_creates_all_expected_columns(self):
        conn = sqlite3.connect(":memory:")
        init_db(conn)
        cursor = conn.execute("PRAGMA table_info(posts)")
        columns = {row[1] for row in cursor.fetchall()}
        expected = {
            "id",
            "tweet_id",
            "feed_source",
            "author_handle",
            "author_name",
            "text",
            "summary",
            "categories",
            "timestamp",
            "likes",
            "reposts",
            "replies",
            "media_urls",
            "scraped_at",
        }
        assert expected.issubset(columns)
        conn.close()


# --- Full Workflow Integration Tests ---


class TestFullWorkflowIntegration:
    def test_posts_inserted_into_database(self, db_conn, sample_posts):
        """Mocked scraper returns posts which are inserted into the database."""
        for post in sample_posts:
            insert_post(db_conn, post)
        cursor = db_conn.execute("SELECT COUNT(*) FROM posts")
        assert cursor.fetchone()[0] == len(sample_posts)

    def test_deduplication_on_second_run(self, db_conn, sample_posts):
        """Running the same posts twice doesn't create duplicates."""
        for post in sample_posts:
            assert insert_post(db_conn, post) == 1
        for post in sample_posts:
            assert insert_post(db_conn, post) == 0
        cursor = db_conn.execute("SELECT COUNT(*) FROM posts")
        assert cursor.fetchone()[0] == len(sample_posts)

    def test_scraped_at_timestamp_is_stored(self, db_conn, sample_posts):
        """Every inserted post has a non-empty scraped_at value."""
        for post in sample_posts:
            insert_post(db_conn, post)
        cursor = db_conn.execute("SELECT scraped_at FROM posts")
        for row in cursor.fetchall():
            assert row[0] is not None
            assert len(row[0]) > 0

    @patch.dict("os.environ", {"SMOOTH_API_KEY": "test-key"})
    @patch("main.SmoothClient")
    def test_main_workflow_end_to_end(self, mock_smooth_cls, sample_posts, capsys):
        """main.main() scrapes all feeds, inserts posts, and prints summary."""
        import db as db_module
        import main
        import scraper as scraper_module

        conn = sqlite3.connect(":memory:")
        init_db(conn)

        mock_smooth_cls.return_value = MagicMock()

        with (
            patch.object(db_module, "init_db", return_value=conn),
            patch.object(scraper_module, "scrape_feed", return_value=sample_posts),
        ):
            main.main()

        # All feeds return the same posts so dedup limits total to len(sample_posts)
        cursor = conn.execute("SELECT COUNT(*) FROM posts")
        assert cursor.fetchone()[0] == len(sample_posts)

        output = capsys.readouterr().out
        assert "new" in output.lower()

        conn.close()


# --- Error Handling Integration Tests ---


class TestErrorHandlingIntegration:
    @patch.dict("os.environ", {"SMOOTH_API_KEY": "test-key"})
    @patch("main.SmoothClient")
    def test_feed_failure_continues_other_feeds(
        self, mock_smooth_cls, sample_posts, capsys
    ):
        """When scraper fails for one feed, other feeds still process."""
        import db as db_module
        import main
        import scraper as scraper_module

        conn = sqlite3.connect(":memory:")
        init_db(conn)

        mock_smooth_cls.return_value = MagicMock()

        side_effects = [Exception("Network error")] + [sample_posts] * (
            len(config.FEEDS) - 1
        )

        with (
            patch.object(db_module, "init_db", return_value=conn),
            patch.object(scraper_module, "scrape_feed", side_effect=side_effects),
        ):
            main.main()

        cursor = conn.execute("SELECT COUNT(*) FROM posts")
        assert cursor.fetchone()[0] == len(sample_posts)

        output = capsys.readouterr().out
        assert "error" in output.lower() or "\u274c" in output

        conn.close()

    @patch.dict("os.environ", {"SMOOTH_API_KEY": "test-key"})
    @patch("main.SmoothClient")
    def test_db_insertion_failure_logged(self, mock_smooth_cls, sample_posts, capsys):
        """When db.insert_post fails, the error is reported in output."""
        import db as db_module
        import main
        import scraper as scraper_module

        conn = sqlite3.connect(":memory:")
        init_db(conn)

        mock_smooth_cls.return_value = MagicMock()

        with (
            patch.object(db_module, "init_db", return_value=conn),
            patch.object(scraper_module, "scrape_feed", return_value=sample_posts),
            patch.object(
                db_module, "insert_post", side_effect=Exception("DB write failed")
            ),
        ):
            main.main()

        output = capsys.readouterr().out
        assert "error" in output.lower() or "\u274c" in output

        conn.close()


# --- Main Summary Integration Tests ---


class TestMainSummaryIntegration:
    @patch.dict("os.environ", {"SMOOTH_API_KEY": "test-key"})
    @patch("main.SmoothClient")
    def test_summary_shows_feed_count(self, mock_smooth_cls, sample_posts, capsys):
        """Summary includes the number of feeds."""
        import db as db_module
        import main
        import scraper as scraper_module

        conn = sqlite3.connect(":memory:")
        init_db(conn)

        mock_smooth_cls.return_value = MagicMock()

        with (
            patch.object(db_module, "init_db", return_value=conn),
            patch.object(scraper_module, "scrape_feed", return_value=sample_posts),
        ):
            main.main()

        output = capsys.readouterr().out
        assert str(len(config.FEEDS)) in output

        conn.close()
