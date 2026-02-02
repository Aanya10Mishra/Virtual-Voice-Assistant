import os
from dotenv import load_dotenv
import groq

load_dotenv()

client = groq.Groq(api_key=os.getenv("GROQ_API_KEY"))

# Try current Groq models
models_to_try = [
    "llama-3.1-8b-instant",
    "llama-3.3-70b-versatile", 
    "mixtral-8x7b-32768",
    "gemma2-9b-it",
]

for model in models_to_try:
    print(f"\n--- Testing: {model} ---")
    try:
        response = client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Hello, my name is Ania. What's your name?"}
            ],
            model=model
        )
        print(f"✅ SUCCESS with {model}")
        print(f"Response: {response.choices[0].message.content}")
        break  # Stop after first success
    except Exception as e:
        print(f"❌ Failed: {e}")