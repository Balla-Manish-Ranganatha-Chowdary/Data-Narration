import requests
import os
import shutil

BASE_URL = "http://127.0.0.1:8002"

def test_upload_lifecycle():
    print("\n[TEST] Upload Lifecycle (Temp Refactor)")
    
    # Create valid CSV
    with open("valid_lifecycle.csv", "w") as f:
        f.write("outcome,feature1\n1,0.5\n0,0.2")
    
    files = {'file': open('valid_lifecycle.csv', 'rb')}
    data = {'target_column': 'outcome'}
    
    try:
        response = requests.post(f"{BASE_URL}/upload", files=files, data=data)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Response Keys: {result.keys()}")
            
            # Verify Analysis
            if "analysis" not in result:
                print("FAILURE: Analysis missing.")
                return

            # Verify Chart
            # We don't get chart filename in response, but we can check if a chart exists in temp/
            # Actually upload_file doesn't return chart_filename. It returns analysis.
            # But it saves it.
            # Let's check if any chart exists in temp/
            if os.path.exists("temp"):
                print(f"DEBUG: Checking temp dir at {os.path.abspath('temp')}")
                temp_files = os.listdir("temp")
                print(f"DEBUG: Temp files found: {temp_files}")
                charts = [f for f in temp_files if f.startswith("chart_") and f.endswith(".png")]
            else:
                print(f"DEBUG: Temp dir not found at {os.path.abspath('temp')}")
                charts = []
            if not charts:
                print("FAILURE: No chart created in temp/.")
            else:
                print(f"SUCCESS: Chart created in temp/ ({charts[0]})")
            
            # Verify Audio (if generated)
            audio_file = result.get("audio_filename")
            if audio_file:
                if os.path.exists(audio_file):
                    print(f"SUCCESS: Audio file exists at {audio_file}")
                    if not audio_file.startswith("temp") and "temp" not in audio_file:
                         print("WARNING: Audio filename does not imply temp dir, but existence check passed.")
                else:
                    print(f"FAILURE: Audio file {audio_file} returned but not found.")
            else:
                print("INFO: Audio not generated (likely missing API key), skipping audio/video check.")

        else:
            print(f"FAILURE: Upload failed with {response.status_code} {response.text}")

    except Exception as e:
        print(f"Request Failed: {e}")
    finally:
        files['file'].close()
        if os.path.exists("valid_lifecycle.csv"):
            os.remove("valid_lifecycle.csv")

if __name__ == "__main__":
    test_upload_lifecycle()
