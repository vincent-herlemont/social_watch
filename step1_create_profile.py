import os
from dotenv import load_dotenv
from smooth import SmoothClient

load_dotenv()

client = SmoothClient(api_key=os.environ["SMOOTH_API_KEY"])

# Open a session to create the profile
print("🔧 Creating X (Twitter) profile session...")
session = client.open_session(
    profile_id="x-automation",
    url="https://x.com"
)

print(f"\n{'='*60}")
print(f"✅ Profile 'x-automation' created!")
print(f"{'='*60}")
print(f"\n🌐 LOGIN URL:")
print(f"   {session.live_url()}")
print(f"\n📋 INSTRUCTIONS:")
print(f"   1. Copy the URL above")
print(f"   2. Open it in your browser")
print(f"   3. Log in to your X (Twitter) account")
print(f"   4. Keep the browser open")
print(f"   5. Come back here and run: python step2_run_task.py")
print(f"\n{'='*60}\n")

# Save session info for next step
with open(".session_info.txt", "w") as f:
    f.write(f"{session.live_id()}\n")
    f.write(f"{session.profile_id()}\n")

print("💾 Session info saved. You can now log in and then run step 2.")
