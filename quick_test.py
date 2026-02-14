import requests

# Test the upload endpoint
files = {'file': open('test_target_col.csv', 'rb')}
data = {'target_column': 'outcome', 'language': 'English'}

try:
    response = requests.post('http://127.0.0.1:8002/upload', files=files, data=data, timeout=30)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
except Exception as e:
    print(f"Error: {e}")
finally:
    files['file'].close()
