import sys
from unittest.mock import MagicMock, patch

import pytest

# Mock dependency modules before importing main
mock_config = MagicMock()
mock_config.FEEDS = [
    {"name": "for_you", "url": "https://x.com"},
    {"name": "following", "url": "https://x.com"},
]
mock_config.SUBJECTS = ["AI", "machine learning"]

mock_db = MagicMock()
mock_scraper = MagicMock()

sys.modules.setdefault("config", mock_config)
sys.modules.setdefault("db", mock_db)
sys.modules.setdefault("scraper", mock_scraper)

import main  # noqa: E402


@pytest.fixture(autouse=True)
def _reset_mocks():
    """Reset all mocks before each test."""
    mock_db.reset_mock(side_effect=True, return_value=True)
    mock_scraper.reset_mock(side_effect=True, return_value=True)
    mock_config.FEEDS = [
        {"name": "for_you", "url": "https://x.com"},
        {"name": "following", "url": "https://x.com"},
    ]
    mock_config.SUBJECTS = ["AI", "machine learning"]
    yield


@pytest.fixture
def mock_session():
    session = MagicMock()
    return session


@pytest.fixture
def mock_client(mock_session):
    client = MagicMock()
    client.open_session.return_value = mock_session
    return client


@pytest.fixture
def sample_posts():
    return [
        {
            "tweet_id": "123",
            "author_handle": "@user1",
            "author_name": "User One",
            "text": "AI is great",
            "summary": "AI discussion post today",
            "categories": ["AI"],
            "timestamp": "2026-02-10T12:00:00Z",
            "likes": 10,
            "reposts": 5,
            "replies": 2,
            "media_urls": [],
        },
        {
            "tweet_id": "456",
            "author_handle": "@user2",
            "author_name": "User Two",
            "text": "ML advances",
            "summary": "Machine learning new advances",
            "categories": ["machine learning"],
            "timestamp": "2026-02-10T12:01:00Z",
            "likes": 20,
            "reposts": 10,
            "replies": 5,
            "media_urls": [],
        },
    ]


class TestMainOrchestration:
    @patch.dict("os.environ", {"SMOOTH_API_KEY": "test-key"})
    @patch("main.SmoothClient")
    def test_main_happy_path(self, mock_smooth_cls, mock_client, sample_posts, capsys):
        """Test successful orchestration: scrape feeds, insert posts, print summary."""
        mock_smooth_cls.return_value = mock_client
        mock_scraper.scrape_feed.return_value = sample_posts
        mock_db.insert_post.return_value = 1

        main.main()

        mock_db.init_db.assert_called_once()
        mock_client.open_session.assert_called_once_with(
            profile_id="x-automation", url="https://x.com"
        )
        assert mock_scraper.scrape_feed.call_count == 2
        assert mock_db.insert_post.call_count == 4  # 2 posts x 2 feeds
        mock_client.open_session.return_value.close.assert_called_once()

        output = capsys.readouterr().out
        assert "4" in output  # total new posts
        assert "2" in output  # number of feeds

    @patch.dict("os.environ", {"SMOOTH_API_KEY": "test-key"})
    @patch("main.SmoothClient")
    def test_main_inserts_each_post(self, mock_smooth_cls, mock_client, sample_posts):
        """Test that each post from scraper is passed to db.insert_post."""
        mock_smooth_cls.return_value = mock_client
        mock_config.FEEDS = [{"name": "for_you", "url": "https://x.com"}]
        mock_scraper.scrape_feed.return_value = sample_posts
        mock_db.insert_post.return_value = 1

        main.main()

        calls = mock_db.insert_post.call_args_list
        assert len(calls) == 2
        # insert_post(conn, post) — post is second positional arg
        assert calls[0][0][1]["tweet_id"] == "123"
        assert calls[1][0][1]["tweet_id"] == "456"


class TestMainErrorHandling:
    @patch.dict("os.environ", {"SMOOTH_API_KEY": "test-key"})
    @patch("main.SmoothClient")
    def test_feed_error_continues_to_next(
        self, mock_smooth_cls, mock_client, sample_posts, capsys
    ):
        """Test that if one feed fails, the next feed is still scraped."""
        mock_smooth_cls.return_value = mock_client
        mock_scraper.scrape_feed.side_effect = [
            Exception("Network error"),
            sample_posts,
        ]
        mock_db.insert_post.return_value = 1

        main.main()

        assert mock_scraper.scrape_feed.call_count == 2
        assert mock_db.insert_post.call_count == 2  # only second feed's posts
        mock_client.open_session.return_value.close.assert_called_once()

        output = capsys.readouterr().out
        assert "Network error" in output

    @patch.dict("os.environ", {"SMOOTH_API_KEY": "test-key"})
    @patch("main.SmoothClient")
    def test_session_closed_even_on_all_failures(
        self, mock_smooth_cls, mock_client, capsys
    ):
        """Test that session is closed even when all feeds fail."""
        mock_smooth_cls.return_value = mock_client
        mock_scraper.scrape_feed.side_effect = Exception("fail")

        main.main()

        mock_client.open_session.return_value.close.assert_called_once()

    @patch.dict("os.environ", {}, clear=True)
    @patch("main.load_dotenv")
    def test_missing_api_key(self, _mock_dotenv, capsys):
        """Test that missing SMOOTH_API_KEY prints error and exits."""
        with pytest.raises(SystemExit):
            main.main()

        output = capsys.readouterr().out
        assert "SMOOTH_API_KEY" in output


class TestMainSummaryOutput:
    @patch.dict("os.environ", {"SMOOTH_API_KEY": "test-key"})
    @patch("main.SmoothClient")
    def test_summary_format(self, mock_smooth_cls, mock_client, sample_posts, capsys):
        """Test summary shows total posts and feed count."""
        mock_smooth_cls.return_value = mock_client
        mock_scraper.scrape_feed.return_value = sample_posts
        mock_db.insert_post.return_value = 1

        main.main()

        output = capsys.readouterr().out
        assert "4" in output
        assert "2" in output
        assert "for_you" in output
        assert "following" in output

    @patch.dict("os.environ", {"SMOOTH_API_KEY": "test-key"})
    @patch("main.SmoothClient")
    def test_summary_with_failed_feed(
        self, mock_smooth_cls, mock_client, sample_posts, capsys
    ):
        """Test summary shows failed feeds in output."""
        mock_smooth_cls.return_value = mock_client
        mock_scraper.scrape_feed.side_effect = [
            Exception("timeout"),
            sample_posts,
        ]
        mock_db.insert_post.return_value = 1

        main.main()

        output = capsys.readouterr().out
        assert "for_you" in output
        assert "following" in output

    @patch.dict("os.environ", {"SMOOTH_API_KEY": "test-key"})
    @patch("main.SmoothClient")
    def test_summary_empty_feeds(self, mock_smooth_cls, mock_client, capsys):
        """Test summary when no feeds configured."""
        mock_smooth_cls.return_value = mock_client
        mock_config.FEEDS = []

        main.main()

        output = capsys.readouterr().out
        assert "0" in output
        mock_client.open_session.return_value.close.assert_called_once()
