import os
from dotenv import load_dotenv
from smooth import SmoothClient

load_dotenv()

client = SmoothClient(api_key=os.environ["SMOOTH_API_KEY"])

# Read session info
try:
    with open(".session_info.txt", "r") as f:
        lines = f.readlines()
        live_id = lines[0].strip()
        profile_id = lines[1].strip()
except FileNotFoundError:
    print("❌ Error: Session info not found. Please run step1_create_profile.py first!")
    exit(1)

print(f"🤖 Running automation task with profile: {profile_id}")
print(f"{'='*60}\n")

handle = client.run(
    task="""
    Search for "@elonmusk" on X (Twitter).
    Find his profile and follow him.
    """,
    profile_id=profile_id
)

result = handle.result()

print(f"\n{'='*60}")
print(f"✅ Task completed!")
print(f"{'='*60}")
print(f"\n📊 Agent response:")
print(f"{result.output}")
print(f"\n🎥 Recording URL: {result.recording_url or 'N/A'}")

# Close the session
client.close_session(live_id)
print(f"\n🔒 Session closed and profile saved.")
print(f"{'='*60}\n")

# Clean up
import os as os_module
if os_module.path.exists(".session_info.txt"):
    os_module.remove(".session_info.txt")
