import requests
import os

BASE_URL = "http://127.0.0.1:8002"

def test_target_col():
    print("\n[TEST] Target Column Verification")
    
    # Create CSV
    with open("target_test.csv", "w") as f:
        f.write("feature1,feature2,outcome\n1,2,0\n3,4,1")
        
    # Case 1: Valid Target
    print("\n1. Testing Valid Target 'outcome'...")
    files = {'file': open('target_test.csv', 'rb')}
    data = {'target_column': 'outcome'}
    try:
        response = requests.post(f"{BASE_URL}/upload", files=files, data=data)
        if response.status_code == 200 and "analysis" in response.json():
            print("SUCCESS: Valid target analyzed.")
        else:
            print(f"FAILURE: Valid target failed. {response.text}")
    except Exception as e: print(f"Error: {e}")
    finally: files['file'].close()

    # Case 2: Invalid Target
    print("\n2. Testing Invalid Target 'wrong_col'...")
    files = {'file': open('target_test.csv', 'rb')}
    data = {'target_column': 'wrong_col'}
    try:
        response = requests.post(f"{BASE_URL}/upload", files=files, data=data)
        # We expect 200 OK but with an "error" key in JSON, OR a 500 if unhandled (but we handle exceptions in main.py)
        # analysis_engine returns {}, None on error.
        # main.py checks `if not top_feats: return {"error": ...}`
        
        json_resp = response.json()
        if "error" in json_resp and "Analysis failed" in json_resp["error"]:
             # This is generic. To be sure, we should maybe check logs or trust that analysis failed.
             # Ideally main.py would pass through the ValueError message. 
             # Currently main.py says: return {"error": "Analysis failed. Check CSV format or column name."}
             print("SUCCESS: Invalid target rejected.")
        else:
             print(f"FAILURE: Invalid target accepted? {json_resp}")

    except Exception as e: print(f"Error: {e}")
    finally: files['file'].close()
    
    if os.path.exists("target_test.csv"):
        os.remove("target_test.csv")

if __name__ == "__main__":
    test_target_col()
