import os
import asyncio
from google import genai
from google.genai import types

async def test_tts():
    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        print("Error: GOOGLE_API_KEY not set.")
        return

    client = genai.Client(api_key=api_key)

    text_to_speak = "Hello! This is a test of the Gemini 2.5 Flash Preview Text to Speech model."

    try:
        print("Generating audio...")
        # Based on documentation patterns for the new SDK
        response = client.models.generate_content(
            model='gemini-2.5-flash-preview-tts',
            contents=[
                types.Content(
                    parts=[types.Part(text=text_to_speak)]
                )
            ],
            config=types.GenerateContentConfig(
                response_modalities=['AUDIO']
            )
        )
        
        # Check if we have audio in the response
        # The response structure for audio might vary, let's inspect it or assume it has parts with inline_data
        if response.candidates and response.candidates[0].content.parts:
            for part in response.candidates[0].content.parts:
                if part.inline_data:
                    audio_bytes = part.inline_data.data
                    with open("test_tts_output.wav", "wb") as f:
                        f.write(audio_bytes)
                    print("Success! Audio saved to test_tts_output.wav")
                    return
        
        print("No audio data found in response.")
        print(response)

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_tts())
