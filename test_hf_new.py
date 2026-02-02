import os
from dotenv import load_dotenv
from huggingface_hub import InferenceClient

load_dotenv()

token = os.getenv("HUGGINGFACE_API_TOKEN")
model = os.getenv("HF_MODEL", "google/flan-t5-base")

print(f"Token exists: {bool(token)}")
print(f"Testing model: {model}")

try:
    client = InferenceClient(token=token)
    
    prompt = "Question: What is the capital of France?\nAnswer:"
    print(f"Sending prompt: {prompt}")
    
    response = client.text_generation(
        prompt,
        model=model,
        max_new_tokens=50,
        temperature=0.5
    )
    
    print(f"SUCCESS! Response: {response}")
    
except Exception as e:
    print(f"ERROR: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()