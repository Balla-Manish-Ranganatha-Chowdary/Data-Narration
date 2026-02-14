"""Direct test of narration engine to capture EXACT error."""
import os, sys, logging
from dotenv import load_dotenv

# Explicit .env path
env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
load_dotenv(env_path)
print(f"[1] .env path: {env_path}")
print(f"[2] .env exists: {os.path.exists(env_path)}")
print(f"[3] API key present: {bool(os.getenv('GOOGLE_API_KEY'))}")
print(f"[4] API key value (first 10): {os.getenv('GOOGLE_API_KEY','MISSING')[:10]}...")

logging.basicConfig(level=logging.DEBUG, format="%(levelname)s: %(message)s")

sys.path.insert(0, os.getcwd())
os.makedirs("temp", exist_ok=True)

from backend.narration_engine import generate_narration

test_insights = {"Area": 0.55, "Rooms": 0.30, "Location": 0.15}
print("\n[5] Calling generate_narration...")

audio_path, script_text = generate_narration(
    test_insights, "Price", "Telugu", output_dir="temp"
)

print(f"\n=== RESULTS ===")
print(f"audio_path: {audio_path}")
print(f"script_text: {script_text[:200] if script_text else 'None'}")

if audio_path and os.path.exists(audio_path):
    print(f"Audio file size: {os.path.getsize(audio_path)} bytes")
    print("SUCCESS!")
else:
    print("FAILED - No audio generated")
