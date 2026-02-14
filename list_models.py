import os
from google import genai
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
client = genai.Client(api_key=api_key)

print("Listing available models...")
try:
    # Correct method for V2 SDK might be different, let's try standard list
    # Actually V2 SDK documentation says client.models.list()
    for m in client.models.list():
        print(f"Model: {m.name}")
        print(f"  Supported generation methods: {m.supported_generation_methods}")
except Exception as e:
    print(f"Error listing models: {e}")
