import os
import requests
from dotenv import load_dotenv

load_dotenv()

token = os.getenv("HUGGINGFACE_API_TOKEN")

# Try multiple API URLs and models
tests = [
    ("https://api-inference.huggingface.co/models/google/flan-t5-base", "google/flan-t5-base"),
    ("https://router.huggingface.co/hf-inference/models/google/flan-t5-base", "google/flan-t5-base"),
    ("https://api-inference.huggingface.co/models/facebook/opt-125m", "facebook/opt-125m"),
]

headers = {"Authorization": f"Bearer {token}"}
payload = {"inputs": "Hello, how are you?"}

for url, model in tests:
    print(f"\n--- Testing: {model} ---")
    print(f"URL: {url}")
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        print(f"Status: {response.status_code}")
        print(f"Response text: {response.text[:500]}")
    except Exception as e:
        print(f"Error: {e}")