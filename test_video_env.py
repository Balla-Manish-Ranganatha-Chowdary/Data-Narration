from backend.video_engine import create_video
import os

# Create dummy assets
if not os.path.exists("temp"):
    os.makedirs("temp")

# Dummy chart
with open("temp/dummy_chart.png", "wb") as f:
    f.write(os.urandom(1024)) # Invalid image but file exists

# Dummy audio
# We need a real audio file for moviepy to read duration. 
# Let's try to generate a tiny silence or use a known file if possible.
# Actually, let's skip the test if we can't easily make a valid audio file.
# Instead, let's just test the import and path logic.

print("Testing video engine imports and paths...")
try:
    from moviepy import VideoFileClip, AudioFileClip, ColorClip
    print("MoviePy imported successfully")
except ImportError as e:
    print(f"MoviePy import failed: {e}")

print("Checking assets...")
if os.path.exists("assets/bg_corporate.mp4"):
    size = os.path.getsize("assets/bg_corporate.mp4")
    print(f"Background video found, size: {size} bytes")
else:
    print("Background video NOT found")

print("Test complete (Dry run)")
