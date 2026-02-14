import os
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
print(f"API Key found: {'Yes' if api_key else 'No'}")
if not api_key:
    exit(1)

client = genai.Client(api_key=api_key)

print("\n--- Testing Text Generation (Gemini 1.5 Flash) ---")
try:
    response = client.models.generate_content(
        model='gemini-1.5-flash',
        contents="Say 'Hello World' in Telugu."
    )
    print(f"Text Response: {response.text}")
except Exception as e:
    print(f"Text Generation Failed: {e}")

print("\n--- Testing Audio Generation (Gemini 1.5 Flash) ---")
# Gemini 1.5 Flash supports audio? Actually mainly 2.0 does.
# But let's check if we can list models again to see what's actually there.
# If 2.5 is failing, we might be stuck.
# Let's try 'gemini-2.0-flash-exp' again but maybe with try/except block to catch crash? 
# No, crash kills process. 
# Let's try 'gemini-1.5-flash' for TEXT and see if it works.
# For AUDIO, we might need a different strategy if 2.0/2.5 crash.

# Let's try to just run text generation first to prove valid API key.
try:
    response = client.models.generate_content(
        model='gemini-1.5-flash',
        contents="Hello, this is a test.",
    )
    print(f"Text Response 2: {response.text}")

except Exception as e:
    print(f"Generation Failed: {e}")
