import os
import sys

from dotenv import load_dotenv
from smooth import SmoothClient

import config
import db
import scraper


def main():
    load_dotenv()

    api_key = os.environ.get("SMOOTH_API_KEY")
    if not api_key:
        print("❌ Error: SMOOTH_API_KEY not found in environment variables")
        print("   Please set it in your .env file or environment")
        sys.exit(1)

    conn = db.init_db()

    client = SmoothClient(api_key=api_key)
    session = client.open_session(profile_id="x-automation", url="https://x.com")

    total_new = 0
    feed_results = {}

    try:
        for feed in config.FEEDS:
            feed_name = feed["name"]
            try:
                print(f"🔍 Scraping feed: {feed_name}...")
                posts = scraper.scrape_feed(session, feed, config.SUBJECTS)
                new_count = 0
                for post in posts:
                    new_count += db.insert_post(conn, post)
                feed_results[feed_name] = new_count
                total_new += new_count
                print(f"   ✅ {feed_name}: {new_count} new post(s)")
            except Exception as e:
                print(f"   ❌ Error scraping feed '{feed_name}': {e}")
                feed_results[feed_name] = None
    finally:
        session.close()

    print(f"\n{'=' * 60}")
    print(f"📊 Found {total_new} new post(s) across {len(config.FEEDS)} feed(s)")
    print(f"{'=' * 60}")
    for name, count in feed_results.items():
        if count is None:
            print(f"   ❌ {name}: failed")
        else:
            print(f"   ✅ {name}: {count} new")
    print(f"{'=' * 60}\n")


if __name__ == "__main__":
    main()
