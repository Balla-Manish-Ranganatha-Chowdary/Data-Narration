import requests
import os

url = "http://localhost:8001/upload"
# Create a dummy CSV with categorical and numerical data
csv_content = """category,value,outcome
A,10,1
B,20,0
A,15,1
C,5,0
B,25,1
"""
files = {'file': ('test_data.csv', csv_content)}
data = {
    'target_column': 'outcome',
    'language': 'English'
}

# Ensure API key is set in environment for the backend to see it
# Note: The backend process needs the env var, setting it here only affects this script usually,
# unless we pass it or run locally. Assuming user has set it or I set it when running uvicorn.

try:
    response = requests.post(url, files=files, data=data)
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        result = response.json()
        print("Analysis Keys:", result.keys())
        print("Script:", result.get('script_text'))
        print("Audio File:", result.get('audio_filename'))
        print("Video File:", result.get('video_filename'))
        
        # Verify file exists (if running locally on same machine)
        if result.get('video_filename') and os.path.exists(result.get('video_filename')):
             print("SUCCESS: Video file created.")
        elif result.get('audio_filename') and os.path.exists(result.get('audio_filename')):
             print("SUCCESS: Audio file created (Video might have failed or skipped).")
        else:
             print("WARNING: Audio filename returned but file not found (might be path issue).")
    else:
        print(response.json())
except Exception as e:
    print(f"Error: {e}")
