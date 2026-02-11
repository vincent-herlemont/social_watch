import os
from dotenv import load_dotenv
from smooth import SmoothClient

load_dotenv()

client = SmoothClient(api_key=os.environ["SMOOTH_API_KEY"])

# Open a session to create the profile
print("🔧 Creating X (Twitter) profile session...")
session = client.open_session(profile_id="x-automation", url="https://x.com")

print(f"\n{'=' * 60}")
print("✅ Profile 'x-automation' created!")
print(f"{'=' * 60}")
print("\n🌐 LOGIN URL:")
print(f"   {session.live_url()}")
print("\n📋 INSTRUCTIONS:")
print("   1. Copy the URL above")
print("   2. Open it in your browser")
print("   3. Log in to your X (Twitter) account")
print("   4. Keep the browser open")
print("   5. Come back here and run: python step2_run_task.py")
print(f"\n{'=' * 60}\n")

# Save session info for next step
with open(".session_info.txt", "w") as f:
    f.write(f"{session.live_id()}\n")
    f.write(f"{session.profile_id()}\n")

print("💾 Session info saved. You can now log in and then run step 2.")
