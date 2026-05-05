import requests

url = "http://localhost:8000/api/export-pdf"
payload = {
    "name": "Test",
    "template": "classic",
    "personal": {"fullName": "John Doe"}
}

try:
    print("Sending request...")
    res = requests.post(url, json=payload, timeout=10)
    print("Status:", res.status_code)
    print("Headers:", res.headers)
    print("Length:", len(res.content))
except Exception as e:
    print("Error:", e)
