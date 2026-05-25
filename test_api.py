import requests

def test_extract(file_path):
    url = 'http://127.0.0.1:5000/api/extract'
    files = {'file': open(file_path, 'rb')}
    try:
        response = requests.post(url, files=files)
        print(f"Testing {file_path}")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json().get('text', 'Error: ' + str(response.json().get('error'))[:100])}")
        print("-" * 20)
    except Exception as e:
        print(f"Failed to connect: {e}")

if __name__ == "__main__":
    test_extract('test_upload.txt')
    test_extract('test_jira.pdf')
