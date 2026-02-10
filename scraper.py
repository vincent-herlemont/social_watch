import json
import logging
import re

logger = logging.getLogger(__name__)


def build_prompt(feed: dict, subjects: list) -> str:
    """Build the Smooth agent prompt for scraping a feed."""
    subjects_str = ", ".join(subjects)

    parts = [f"Navigate to {feed['url']}."]

    if "tab" in feed:
        parts.append(f'Click on the "{feed["tab"]}" tab.')

    parts.append(
        "Scroll through the feed and read approximately 20 posts. "
        f"Filter posts that relate to any of these subjects: {subjects_str}. "
        "For each matching post, extract the following information and return as a JSON array: "
        "tweet_id (the post's unique ID from the URL), "
        "author_handle (the @username), "
        "author_name (the display name), "
        "text (the full post text), "
        "summary (a 5-word summary of the post), "
        "categories (array of matching subjects from the list), "
        "timestamp (when the post was made), "
        "likes (number of likes), "
        "reposts (number of reposts), "
        "replies (number of replies), "
        "media_urls (array of URLs of any images or videos). "
        "Return ONLY a valid JSON array, no other text."
    )

    return " ".join(parts)


def parse_response(output: str) -> list:
    """Parse the JSON response from the Smooth agent."""
    if not output:
        return []

    # Try direct parse
    try:
        data = json.loads(output)
        if isinstance(data, list):
            return data
        return []
    except json.JSONDecodeError:
        pass

    # Try to find JSON array in output
    match = re.search(r"\[.*\]", output, re.DOTALL)
    if match:
        try:
            data = json.loads(match.group())
            if isinstance(data, list):
                return data
        except json.JSONDecodeError:
            pass

    return []


def scrape_feed(client, profile_id: str, feed: dict, subjects: list) -> list[dict]:
    """Scrape a feed and return matching posts."""
    try:
        prompt = build_prompt(feed, subjects)
        handle = client.run(task=prompt, profile_id=profile_id)
        result = handle.result()
        return parse_response(result.output)
    except Exception as e:
        logger.error("Failed to scrape feed %s: %s", feed.get("name", "unknown"), e)
        return []
