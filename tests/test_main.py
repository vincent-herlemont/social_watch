from unittest.mock import MagicMock, patch

import pytest

import main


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


MOCK_FEEDS_2 = [
    {"name": "for_you", "url": "https://x.com"},
    {"name": "following", "url": "https://x.com"},
]
MOCK_SUBJECTS = ["AI", "machine learning"]


class TestMainOrchestration:
    @patch.dict("os.environ", {"SMOOTH_API_KEY": "test-key"})
    @patch("main.scraper")
    @patch("main.db")
    @patch("main.config")
    @patch("main.SmoothClient")
    def test_main_happy_path(
        self, mock_smooth_cls, mock_config, mock_db, mock_scraper, sample_posts, capsys
    ):
        """Test successful orchestration: scrape feeds, insert posts, print summary."""
        mock_config.FEEDS = MOCK_FEEDS_2
        mock_config.SUBJECTS = MOCK_SUBJECTS
        mock_smooth_cls.return_value = MagicMock()
        mock_scraper.scrape_feed.return_value = sample_posts
        mock_db.insert_post.return_value = 1

        main.main()

        mock_db.init_db.assert_called_once()
        assert mock_scraper.scrape_feed.call_count == 2
        # Verify scraper called with (client, profile_id, feed, subjects)
        first_call = mock_scraper.scrape_feed.call_args_list[0]
        assert first_call[0][0] is mock_smooth_cls.return_value
        assert first_call[0][1] == "x-automation"
        assert first_call[0][2] == {"name": "for_you", "url": "https://x.com"}
        assert first_call[0][3] == MOCK_SUBJECTS
        assert mock_db.insert_post.call_count == 4  # 2 posts x 2 feeds

        output = capsys.readouterr().out
        assert "4" in output  # total new posts
        assert "2" in output  # number of feeds

    @patch.dict("os.environ", {"SMOOTH_API_KEY": "test-key"})
    @patch("main.scraper")
    @patch("main.db")
    @patch("main.config")
    @patch("main.SmoothClient")
    def test_main_inserts_each_post(
        self, mock_smooth_cls, mock_config, mock_db, mock_scraper, sample_posts
    ):
        """Test that each post from scraper is passed to db.insert_post."""
        mock_config.FEEDS = [{"name": "for_you", "url": "https://x.com"}]
        mock_config.SUBJECTS = MOCK_SUBJECTS
        mock_smooth_cls.return_value = MagicMock()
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
    @patch("main.scraper")
    @patch("main.db")
    @patch("main.config")
    @patch("main.SmoothClient")
    def test_feed_error_continues_to_next(
        self,
        mock_smooth_cls,
        mock_config,
        mock_db,
        mock_scraper,
        sample_posts,
        capsys,
    ):
        """Test that if one feed fails, the next feed is still scraped."""
        mock_config.FEEDS = MOCK_FEEDS_2
        mock_config.SUBJECTS = MOCK_SUBJECTS
        mock_smooth_cls.return_value = MagicMock()
        mock_scraper.scrape_feed.side_effect = [
            Exception("Network error"),
            sample_posts,
        ]
        mock_db.insert_post.return_value = 1

        main.main()

        assert mock_scraper.scrape_feed.call_count == 2
        assert mock_db.insert_post.call_count == 2  # only second feed's posts

        output = capsys.readouterr().out
        assert "Network error" in output

    @patch.dict("os.environ", {"SMOOTH_API_KEY": "test-key"})
    @patch("main.scraper")
    @patch("main.db")
    @patch("main.config")
    @patch("main.SmoothClient")
    def test_all_feeds_attempted_on_failures(
        self, mock_smooth_cls, mock_config, mock_db, mock_scraper, capsys
    ):
        """Test that all feeds are attempted even when some fail."""
        mock_config.FEEDS = MOCK_FEEDS_2
        mock_config.SUBJECTS = MOCK_SUBJECTS
        mock_smooth_cls.return_value = MagicMock()
        mock_scraper.scrape_feed.side_effect = Exception("fail")

        main.main()

        assert mock_scraper.scrape_feed.call_count == 2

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
    @patch("main.scraper")
    @patch("main.db")
    @patch("main.config")
    @patch("main.SmoothClient")
    def test_summary_format(
        self, mock_smooth_cls, mock_config, mock_db, mock_scraper, sample_posts, capsys
    ):
        """Test summary shows total posts and feed count."""
        mock_config.FEEDS = MOCK_FEEDS_2
        mock_config.SUBJECTS = MOCK_SUBJECTS
        mock_smooth_cls.return_value = MagicMock()
        mock_scraper.scrape_feed.return_value = sample_posts
        mock_db.insert_post.return_value = 1

        main.main()

        output = capsys.readouterr().out
        assert "4" in output
        assert "2" in output
        assert "for_you" in output
        assert "following" in output

    @patch.dict("os.environ", {"SMOOTH_API_KEY": "test-key"})
    @patch("main.scraper")
    @patch("main.db")
    @patch("main.config")
    @patch("main.SmoothClient")
    def test_summary_with_failed_feed(
        self, mock_smooth_cls, mock_config, mock_db, mock_scraper, sample_posts, capsys
    ):
        """Test summary shows failed feeds in output."""
        mock_config.FEEDS = MOCK_FEEDS_2
        mock_config.SUBJECTS = MOCK_SUBJECTS
        mock_smooth_cls.return_value = MagicMock()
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
    @patch("main.scraper")
    @patch("main.db")
    @patch("main.config")
    @patch("main.SmoothClient")
    def test_summary_empty_feeds(
        self, mock_smooth_cls, mock_config, mock_db, mock_scraper, capsys
    ):
        """Test summary when no feeds configured."""
        mock_config.FEEDS = []
        mock_config.SUBJECTS = MOCK_SUBJECTS
        mock_smooth_cls.return_value = MagicMock()

        main.main()

        output = capsys.readouterr().out
        assert "0" in output
