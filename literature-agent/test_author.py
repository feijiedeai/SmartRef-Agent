import requests

BASE_URL = "http://localhost:5000"

text = """[1] SMITH J, DOE A. Machine Learning. Nature, 2023.
[2] smith j, doe a. Machine Learning. Nature, 2023.
[3] Smith J, Doe A. Machine Learning. Nature, 2023."""

r1 = requests.post(f"{BASE_URL}/api/parse", json={"text": text})
data1 = r1.json()

r2 = requests.post(f"{BASE_URL}/api/validate", json={"references": data1["references"]})
data2 = r2.json()

for i, result in enumerate(data2["results"], 1):
    print(f"[{i}] Status: {result['status']}")
    print(f"    All errors: {result['errors']}")
    print()
