"""Test upload with sample file"""
import requests

sample_file = "sample_files/research/neural_networks_overfitting.txt"

print(f"Uploading: {sample_file}")

with open(sample_file, "rb") as f:
    files = {"file": (sample_file, f, "text/plain")}
    response = requests.post("http://localhost:8000/api/documents/upload", files=files)

print(f"Status: {response.status_code}")
if response.headers.get('content-type', '').startswith('application/json'):
    import json
    print(json.dumps(response.json(), indent=2))
else:
    print(response.text)
