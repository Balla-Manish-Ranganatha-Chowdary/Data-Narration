import requests
import os

BASE_URL = "http://127.0.0.1:8002"

def test_file_size_limit():
    print("\n[TEST] File Size Limit (2MB)")
    
    # Create large file (3MB)
    with open("large_file.csv", "wb") as f:
        f.write(b"0" * (3 * 1024 * 1024))
        
    files = {'file': open('large_file.csv', 'rb')}
    data = {'target_column': 'outcome'}
    
    try:
        response = requests.post(f"{BASE_URL}/upload", files=files, data=data)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        
        if response.status_code == 200:
            json_resp = response.json()
            if "error" in json_resp and "File too large" in json_resp["error"]:
                print("SUCCESS: Large file rejected correctly.")
            else:
                 print("FAILURE: Large file was NOT rejected or wrong error.")
        else:
            print(f"FAILURE: Unexpected status code {response.status_code}")

    except Exception as e:
        print(f"Request Failed: {e}")
    finally:
        files['file'].close()
        if os.path.exists("large_file.csv"):
            os.remove("large_file.csv")

    print("\n[TEST] Valid File Size (<2MB)")
    # Create small valid file
    with open("small_file.csv", "w") as f:
        f.write("col1,col2\n1,2")
        
    files_small = {'file': open('small_file.csv', 'rb')}
    
    try:
        # We expect a regular analysis error or success, but NOT "File too large"
        response = requests.post(f"{BASE_URL}/upload", files=files_small, data={'target_column': 'col1'})
        print(f"Status Code: {response.status_code}")
        resp_json = response.json()
        
        if "error" in resp_json and "File too large" in resp_json["error"]:
             print("FAILURE: Small file was incorrectly rejected as too large.")
        else:
             print("SUCCESS: Small file passed size check (even if analysis failed for other reasons).")
             
    except Exception as e:
        print(f"Request Failed: {e}")
    finally:
        files_small['file'].close()
        if os.path.exists("small_file.csv"):
            os.remove("small_file.csv")

if __name__ == "__main__":
    test_file_size_limit()
