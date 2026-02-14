"""Test which TTS model works with this API key."""
import os, sys, wave, struct
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
client = genai.Client(api_key=api_key)

os.makedirs("temp", exist_ok=True)

# List all models that contain 'tts' or 'flash' to find the right one
print("=== Listing relevant models ===")
try:
    for m in client.models.list():
        name = m.name
        if 'tts' in name.lower() or '2.5' in name or '2.0' in name:
            print(f"  Model: {name}")
except Exception as e:
    print(f"Error listing: {e}")

# Test TTS models in preference order
tts_models = [
    'gemini-2.5-flash-preview-tts',
    'gemini-2.5-flash-tts', 
    'gemini-2.0-flash-exp',
    'gemini-2.0-flash',
]

test_text = "Hello, this is a test of the text to speech system."

for model_name in tts_models:
    print(f"\n=== Testing TTS: {model_name} ===")
    try:
        response = client.models.generate_content(
            model=model_name,
            contents=test_text,
            config=types.GenerateContentConfig(
                response_modalities=['AUDIO'],
                speech_config=types.SpeechConfig(
                    voice_config=types.VoiceConfig(
                        prebuilt_voice_config=types.PrebuiltVoiceConfig(
                            voice_name='Kore'
                        )
                    )
                )
            )
        )
        
        if response.candidates and response.candidates[0].content.parts:
            for part in response.candidates[0].content.parts:
                if part.inline_data:
                    audio_data = part.inline_data.data
                    mime = part.inline_data.mime_type
                    print(f"  SUCCESS! Got {len(audio_data)} bytes, mime: {mime}")
                    
                    # Save based on mime type
                    if 'wav' in mime or 'pcm' in mime:
                        # Save as WAV
                        filepath = f"temp/test_tts_{model_name.replace('/', '_')}.wav"
                        # If raw PCM, wrap in WAV header
                        with open(filepath, "wb") as f:
                            # Write WAV header for raw PCM data
                            import struct
                            sample_rate = 24000
                            num_channels = 1
                            bits_per_sample = 16
                            data_size = len(audio_data)
                            f.write(b'RIFF')
                            f.write(struct.pack('<I', 36 + data_size))
                            f.write(b'WAVE')
                            f.write(b'fmt ')
                            f.write(struct.pack('<I', 16))
                            f.write(struct.pack('<H', 1))  # PCM
                            f.write(struct.pack('<H', num_channels))
                            f.write(struct.pack('<I', sample_rate))
                            f.write(struct.pack('<I', sample_rate * num_channels * bits_per_sample // 8))
                            f.write(struct.pack('<H', num_channels * bits_per_sample // 8))
                            f.write(struct.pack('<H', bits_per_sample))
                            f.write(b'data')
                            f.write(struct.pack('<I', data_size))
                            f.write(audio_data)
                        print(f"  Saved to {filepath}")
                    else:
                        filepath = f"temp/test_tts_{model_name.replace('/', '_')}.mp3"
                        with open(filepath, "wb") as f:
                            f.write(audio_data)
                        print(f"  Saved to {filepath}")
                    
                    print(f"\n>>> WORKING MODEL FOUND: {model_name} <<<")
                    sys.exit(0)
        else:
            print("  No audio data in response")
    except Exception as e:
        print(f"  FAILED: {e}")

print("\n>>> No TTS model worked! <<<")
