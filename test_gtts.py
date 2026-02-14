from gtts import gTTS
import os

print("Testing gTTS...")
try:
    tts = gTTS(text="Hello, this is a gTTS test.", lang='en')
    tts.save("temp/test_gtts.mp3")
    print("gTTS success! Saved to temp/test_gtts.mp3")
except Exception as e:
    print(f"gTTS failed: {e}")
