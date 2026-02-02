import os
from dotenv import load_dotenv
from huggingface_hub import InferenceApi

load_dotenv()

token = os.getenv("HUGGINGFACE_API_TOKEN")
model = os.getenv("HF_MODEL", "google/flan-t5-base")

print(f"Testing model: {model}")

try:
    hf_inference = InferenceApi(repo_id=model, token=token)
    
    test_prompt = "User: Hello, how are you?\nAssistant:"
    print(f"Sending prompt: {test_prompt}")
    
    response = hf_inference(test_prompt, parameters={"max_new_tokens": 50, "temperature": 0.2})
    
    print(f"Response type: {type(response)}")
    print(f"Response: {response}")
    
except Exception as e:
    print(f"ERROR: {type(e).__name__}: {e}")