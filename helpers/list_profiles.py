import os
import sys
from dotenv import load_dotenv
from smooth import SmoothClient

load_dotenv()


def main():
    try:
        api_key = os.environ.get("SMOOTH_API_KEY")
        if not api_key:
            print("❌ Error: SMOOTH_API_KEY not found in environment variables")
            print("   Please set it in your .env file or environment")
            sys.exit(1)

        client = SmoothClient(api_key=api_key)
        profiles = client.list_profiles()

        print("\n" + "=" * 60)
        print("🗂️  SMOOTH BROWSER PROFILES")
        print("=" * 60 + "\n")

        if profiles:
            print(f"Found {len(profiles)} profile(s):\n")
            for idx, profile in enumerate(profiles, 1):
                print(f"  {idx}. {profile.id}")
            print()
        else:
            print("  No profiles found.")
            print("  Profiles will be created automatically when opening sessions.\n")

        print("=" * 60 + "\n")

    except KeyError as e:
        print(f"❌ Error: Missing environment variable {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
