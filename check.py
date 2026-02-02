# name=check_hf_model.py
from huggingface_hub import HfApi
import os
from dotenv import load_dotenv

load_dotenv()
token = os.getenv("HUGGINGFACE_API_TOKEN")
model = os.getenv("HF_MODEL", "google/flan-t5-base")

api = HfApi(token=token)
try:
    info = api.model_info(model)
    print("Model found:", model)
    print("Private:", info.private)
    print("Likes:", getattr(info, "likes", "N/A"))
    print("Downloads:", getattr(info, "downloads", "N/A"))
except Exception as e:
    print("Model not accessible:", e)