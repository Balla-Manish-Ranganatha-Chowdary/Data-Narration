from backend.video_engine import create_video
import os

# Create dummy chart
with open("test_chart.png", "wb") as f:
    f.write(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x01\x00\x00\x00\x01\x00\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\xff\xff?\x00\x05\xfe\x02\xfe\x0c\xf0\x01\x00\x00\x00\x00IEND\xaeB`\x82") 
    # That was a very minimal PNG header/chunk, might fail PIL? 
    # Let's use a robust way or just rely on ImageClip handling error if file is bad.
    # Actually ImageClip needs a valid image. 
    # Let's generate a simple image using PIL if available, or just assume we have one.
    pass

import matplotlib.pyplot as plt
plt.figure()
plt.plot([1,2],[1,2])
plt.savefig("test_chart.png")

# Create dummy audio (1 sec silence)
# We can use moviepy to generate silence audio file?
from moviepy import AudioClip
def make_frame(t): return 0
audioclip = AudioClip(make_frame, duration=2)
audioclip.write_audiofile("test_audio.mp3", fps=44100)

print("Starting Video Generation Test...")
try:
    video_file = create_video("test_chart.png", "test_audio.mp3")
    print(f"Video created: {video_file}")
    if video_file and os.path.exists(video_file):
        print("SUCCESS: Video engine works.")
    else:
        print("FAILURE: Video engine returned None or file missing.")
except Exception as e:
    print(f"ERROR: {e}")
