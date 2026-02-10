import os
import sys
import argparse
from dotenv import load_dotenv
from smooth import SmoothClient

load_dotenv()

def delete_single_profile(client, profile_id):
    """Delete a single profile by ID."""
    try:
        client.delete_profile(profile_id)
        print(f"  ✅ Successfully deleted profile: {profile_id}")
        return True
    except Exception as e:
        print(f"  ❌ Failed to delete profile {profile_id}: {e}")
        return False

def delete_all_profiles(client):
    """Delete all profiles with confirmation."""
    try:
        profiles = client.list_profiles()

        if not profiles:
            print("\n  No profiles found to delete.\n")
            return

        print(f"\n⚠️  WARNING: This will delete {len(profiles)} profile(s):")
        for idx, profile in enumerate(profiles, 1):
            print(f"  {idx}. {profile.id}")

        print("\n  This action cannot be undone!")
        confirmation = input("\nType 'yes' to confirm deletion: ").strip().lower()

        if confirmation != 'yes':
            print("\n❌ Deletion cancelled.\n")
            return

        print("\n🗑️  Deleting profiles...\n")
        success_count = 0
        fail_count = 0

        for profile in profiles:
            if delete_single_profile(client, profile.id):
                success_count += 1
            else:
                fail_count += 1

        print(f"\n{'='*60}")
        print(f"✅ Deleted: {success_count} profile(s)")
        if fail_count > 0:
            print(f"❌ Failed: {fail_count} profile(s)")
        print(f"{'='*60}\n")

    except Exception as e:
        print(f"❌ Error listing profiles: {e}")
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(
        description="Delete Smooth browser profiles",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Delete specific profiles
  python delete_profiles.py profile_id_1 profile_id_2

  # Delete all profiles
  python delete_profiles.py --all
        """
    )

    parser.add_argument(
        'profile_ids',
        nargs='*',
        help='Profile IDs to delete'
    )

    parser.add_argument(
        '--all',
        action='store_true',
        help='Delete all profiles (will prompt for confirmation)'
    )

    args = parser.parse_args()

    # Validate arguments
    if not args.all and not args.profile_ids:
        parser.error("Please specify profile IDs to delete or use --all flag")

    if args.all and args.profile_ids:
        parser.error("Cannot use --all flag with specific profile IDs")

    # Check API key
    api_key = os.environ.get("SMOOTH_API_KEY")
    if not api_key:
        print("❌ Error: SMOOTH_API_KEY not found in environment variables")
        print("   Please set it in your .env file or environment")
        sys.exit(1)

    try:
        client = SmoothClient(api_key=api_key)

        print("\n" + "="*60)
        print("🗑️  DELETE SMOOTH PROFILES")
        print("="*60 + "\n")

        if args.all:
            delete_all_profiles(client)
        else:
            print(f"Deleting {len(args.profile_ids)} profile(s)...\n")
            success_count = 0
            fail_count = 0

            for profile_id in args.profile_ids:
                if delete_single_profile(client, profile_id):
                    success_count += 1
                else:
                    fail_count += 1

            print(f"\n{'='*60}")
            print(f"✅ Deleted: {success_count} profile(s)")
            if fail_count > 0:
                print(f"❌ Failed: {fail_count} profile(s)")
            print(f"{'='*60}\n")

    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
