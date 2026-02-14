"""End-to-end pipeline test. Runs WITHOUT the web server."""
import os, sys, logging
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.DEBUG, format="%(asctime)s %(levelname)s: %(message)s")

sys.path.insert(0, os.getcwd())

from backend.analysis_engine import analyze_and_plot
from backend.narration_engine import generate_narration
from backend.video_engine import create_video

OUTPUT = "temp"
os.makedirs(OUTPUT, exist_ok=True)

# ── 1. Create a small dummy CSV ─────────────────────────────────────
import pandas as pd, numpy as np
csv_path = os.path.join(OUTPUT, "test_input.csv")
pd.DataFrame({
    'Price':  np.random.randint(500, 2000, 50),
    'Area':   np.random.randint(600, 3000, 50),
    'Rooms':  np.random.choice([1,2,3,4], 50),
}).to_csv(csv_path, index=False)

# ── 2. Analyse ──────────────────────────────────────────────────────
print("\n[1/4] Analysing CSV...")
with open(csv_path, 'rb') as f:
    feats, img = analyze_and_plot(f, 'Price')
assert feats, "Analysis returned no features"
chart = os.path.join(OUTPUT, "test_chart.png")
with open(chart, "wb") as f:
    f.write(img.getbuffer())
print(f"  Features: {feats}")
print(f"  Chart: {chart} ({os.path.getsize(chart)} bytes)")

# ── 3. Narration ────────────────────────────────────────────────────
print("\n[2/4] Generating narration...")
audio, script = generate_narration(feats, 'Price', 'Telugu', output_dir=OUTPUT)
print(f"  Script: {script[:80] if script else 'NONE'}...")
print(f"  Audio: {audio} ({os.path.getsize(audio) if audio else 0} bytes)")
assert audio and os.path.exists(audio), "Audio generation FAILED"

# ── 4. Video ────────────────────────────────────────────────────────
print("\n[3/4] Creating video...")
video = create_video(chart, audio, output_dir=OUTPUT)
print(f"  Video: {video}")
if video:
    size = os.path.getsize(video)
    print(f"  Size: {size} bytes")
    assert size > 1000, f"Video file too small ({size} bytes)"
    print(f"\n[4/4] ✅ SUCCESS! Video at: {os.path.abspath(video)}")
else:
    print("\n[4/4] ❌ FAILED – video not created")
    sys.exit(1)
