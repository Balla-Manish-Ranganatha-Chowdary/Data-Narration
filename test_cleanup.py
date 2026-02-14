import requests
import os

BASE_URL = "http://127.0.0.1:8002"

def test_cleanup():
    print("\n[TEST] Cleanup Endpoint")
    
    # Create temp folder if not exists
    if not os.path.exists("temp"):
        os.makedirs("temp")

    # Create dummy files
    files_to_create = [
        "temp/chart_dummy.png",
        "temp/narration_dummy.mp3",
        "temp/final_video_dummy.mp4",
        "dummy_upload.csv", # Root CSV
        "safe_file.txt"
    ]
    
    for f in files_to_create:
        with open(f, "w") as fp:
            fp.write("dummy content")
            
    # Create assets folder and file to verify preservation
    if not os.path.exists("assets"):
        os.makedirs("assets")
    with open("assets/bg_corporate.mp4", "w") as f:
        f.write("safe video")

    # Verify creation
    for f in files_to_create:
        if not os.path.exists(f):
            print(f"FAILED: Could not create {f}")
            return

    try:
        response = requests.delete(f"{BASE_URL}/cleanup")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            # Check deletion
            deleted = True
            # Temp files should be gone
            for f in ["temp/chart_dummy.png", "temp/narration_dummy.mp3", "temp/final_video_dummy.mp4"]:
                if os.path.exists(f):
                    print(f"FAILURE: {f} was NOT deleted.")
                    deleted = False
            
            # Root CSV should be gone
            if os.path.exists("dummy_upload.csv"):
                 print(f"FAILURE: dummy_upload.csv was NOT deleted.")
                 deleted = False
            
            # Check safety
            if not os.path.exists("safe_file.txt"):
                 print(f"FAILURE: safe_file.txt was DELETED incorrectly.")
                 deleted = False
            
            if not os.path.exists("assets/bg_corporate.mp4"):
                 print(f"FAILURE: assets/bg_corporate.mp4 was DELETED incorrectly.")
                 deleted = False
            
            # Check if temp dir exists (it should be recreated)
            if not os.path.exists("temp"):
                 print("WARNING: temp directory does not exist (it should be recreated).")

            if deleted:
                print("SUCCESS: Cleanup worked as expected (Temp cleaned, Assets preserved).")
                
    except Exception as e:
        print(f"Request Failed: {e}")
    finally:
        # Cleanup safe file
        if os.path.exists("safe_file.txt"):
            os.remove("safe_file.txt")
            
if __name__ == "__main__":
    test_cleanup()
