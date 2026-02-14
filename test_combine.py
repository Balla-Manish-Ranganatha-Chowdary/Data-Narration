from moviepy import ColorClip, AudioFileClip, CompositeVideoClip
import os

audio_path = "temp/narration_gtts_17ccaafd.mp3"
output_path = "temp/test_combine.mp4"

print(f"Testing combination with audio: {audio_path}")

try:
    if not os.path.exists(audio_path):
        # Find any mp3 in temp if specific one missing (cleaned up?)
        mp3s = [f for f in os.listdir("temp") if f.endswith(".mp3")]
        if mp3s:
            audio_path = os.path.join("temp", mp3s[0])
            print(f"Using alternative audio: {audio_path}")
        else:
            print("No audio file found to test!")
            exit(1)

    print("Loading audio...")
    audio = AudioFileClip(audio_path)
    print(f"Audio duration: {audio.duration}")
    
    print("Creating video clip...")
    video = ColorClip(size=(640, 480), color=(0, 0, 255), duration=audio.duration + 1)
    
    print("Setting audio...")
    final = video.with_audio(audio)
    
    print("Writing videofile...")
    final.write_videofile(output_path, fps=24)
    print("Success!")

except Exception as e:
    print(f"Combine failed: {e}")
