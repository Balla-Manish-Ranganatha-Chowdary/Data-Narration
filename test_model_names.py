import os
from google import genai
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
client = genai.Client(api_key=api_key)

models_to_try = [
    "gemini-2.0-flash",
    "gemini-2.0-flash-exp",
    "gemini-1.5-flash",
    "gemini-1.5-flash-latest",
    "gemini-1.5-flash-001",
    "gemini-1.0-pro",
    "models/gemini-1.5-flash"
]

print("--- Testing Text Generation Models ---")
for model_name in models_to_try:
    print(f"Testing {model_name}...")
    try:
        response = client.models.generate_content(
            model=model_name,
            contents="Say 'Hello' in English."
        )
        print(f"SUCCESS with {model_name}: {response.text}")
        break  # Stop after first success
    except Exception as e:
        print(f"FAILED {model_name}: {e}")
