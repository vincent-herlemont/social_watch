import json
from unittest.mock import MagicMock

from scraper import build_prompt, parse_response, scrape_feed


class TestBuildPrompt:
    def test_includes_feed_url(self):
        feed = {"name": "flutter", "url": "https://x.com/search?q=flutter"}
        prompt = build_prompt(feed, ["AI"])
        assert "https://x.com/search?q=flutter" in prompt

    def test_includes_tab_for_home_feed(self):
        feed = {"name": "for_you", "url": "https://x.com/home", "tab": "For you"}
        prompt = build_prompt(feed, ["AI"])
        assert "For you" in prompt
        assert "tab" in prompt.lower()

    def test_no_tab_for_search_feed(self):
        feed = {"name": "flutter", "url": "https://x.com/search?q=flutter"}
        prompt = build_prompt(feed, ["AI"])
        assert "tab" not in prompt.lower() or "click" not in prompt.lower()

    def test_includes_all_subjects(self):
        subjects = ["AI", "LLM", "Robotics"]
        feed = {"name": "test", "url": "https://x.com/search?q=test"}
        prompt = build_prompt(feed, subjects)
        for subject in subjects:
            assert subject in prompt

    def test_requests_json_output(self):
        feed = {"name": "test", "url": "https://x.com/search?q=test"}
        prompt = build_prompt(feed, ["AI"])
        assert "JSON" in prompt or "json" in prompt

    def test_requests_required_fields(self):
        feed = {"name": "test", "url": "https://x.com/search?q=test"}
        prompt = build_prompt(feed, ["AI"])
        for field in [
            "tweet_id",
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
        ]:
            assert field in prompt


class TestParseResponse:
    def test_valid_json_array(self):
        data = [{"tweet_id": "123", "author_handle": "@test", "text": "hello"}]
        result = parse_response(json.dumps(data))
        assert result == data

    def test_json_with_surrounding_text(self):
        data = [{"tweet_id": "456", "text": "world"}]
        output = f"Here are the results:\n{json.dumps(data)}\nDone!"
        result = parse_response(output)
        assert result == data

    def test_malformed_json(self):
        result = parse_response("{not valid json[}")
        assert result == []

    def test_empty_string(self):
        result = parse_response("")
        assert result == []

    def test_empty_json_array(self):
        result = parse_response("[]")
        assert result == []

    def test_non_array_json(self):
        result = parse_response('{"key": "value"}')
        assert result == []


class TestScrapeFeed:
    def test_success(self):
        posts = [
            {
                "tweet_id": "123",
                "author_handle": "@user",
                "author_name": "User",
                "text": "AI is amazing",
                "summary": "User excited about AI",
                "categories": ["AI"],
                "timestamp": "2026-02-10T12:00:00Z",
                "likes": 42,
                "reposts": 5,
                "replies": 3,
                "media_urls": [],
            }
        ]
        mock_result = MagicMock()
        mock_result.output = json.dumps(posts)

        mock_handle = MagicMock()
        mock_handle.result.return_value = mock_result

        mock_client = MagicMock()
        mock_client.run.return_value = mock_handle

        feed = {"name": "test", "url": "https://x.com/search?q=test"}
        result = scrape_feed(mock_client, "profile-1", feed, ["AI"])

        assert result == posts
        mock_client.run.assert_called_once()

    def test_error_returns_empty_list(self):
        mock_client = MagicMock()
        mock_client.run.side_effect = Exception("Network error")

        feed = {"name": "test", "url": "https://x.com/search?q=test"}
        result = scrape_feed(mock_client, "profile-1", feed, ["AI"])

        assert result == []

    def test_malformed_response_returns_empty_list(self):
        mock_result = MagicMock()
        mock_result.output = "Sorry, I couldn't find any posts."

        mock_handle = MagicMock()
        mock_handle.result.return_value = mock_result

        mock_client = MagicMock()
        mock_client.run.return_value = mock_handle

        feed = {"name": "test", "url": "https://x.com/search?q=test"}
        result = scrape_feed(mock_client, "profile-1", feed, ["AI"])

        assert result == []
