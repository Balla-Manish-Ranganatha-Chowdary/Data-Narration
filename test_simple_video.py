from moviepy import ColorClip
import os

print("Testing simple video generation...")
try:
    clip = ColorClip(size=(640, 480), color=(255, 0, 0), duration=5)
    clip.write_videofile("temp/test_simple.mp4", fps=24)
    print("Simple video generation success!")
except Exception as e:
    print(f"Simple video generation failed: {e}")
