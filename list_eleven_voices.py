import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

ELEVEN_API_KEY = os.getenv("ELEVENLABS_API_KEY")
if not ELEVEN_API_KEY:
    print("No ELEVENLABS_API_KEY found in environment or .env. Please set ELEVENLABS_API_KEY and retry.")
    raise SystemExit(1)

url = "https://api.elevenlabs.io/v1/voices"
headers_variants = [
    {"xi-api-key": ELEVEN_API_KEY},                    # common header used by ElevenLabs SDK
    {"Authorization": f"Bearer {ELEVEN_API_KEY}"},     # alternate style some SDKs accept
]

for headers in headers_variants:
    print("\nTrying request with headers:", ", ".join(headers.keys()))
    try:
        resp = requests.get(url, headers=headers, timeout=15)
    except Exception as e:
        print("Request error:", e)
        continue

    print("HTTP status:", resp.status_code)
    # Try to parse JSON
    try:
        data = resp.json()
        print("Response JSON (truncated to 2000 chars):")
        print(json.dumps(data, indent=2)[:2000])
    except Exception:
        print("Non-JSON response body (first 1000 chars):")
        print(resp.text[:1000])
        data = None

    # If request was not OK, print body and try next header style
    if not resp.ok:
        print("Request returned non-OK status. Try checking your API key, or check ElevenLabs dashboard for voice access.")
        # continue to next header variant
        continue

    # If data present, try to list voices
    voices = None
    if isinstance(data, dict):
        # Typical ElevenLabs response: { "voices": [ ... ] }
        voices = data.get("voices") or data.get("data") or None
    elif isinstance(data, list):
        voices = data

    if not voices:
        print("No voices list found in response. Full JSON printed above.")
    else:
        print("\nDetected voices:")
        for v in voices:
            try:
                if isinstance(v, dict):
                    vid = v.get("voice_id") or v.get("id") or v.get("voiceId") or v.get("name")
                    name = v.get("name") or v.get("display_name") or v.get("label") or ""
                    print(f"- voice_id: {vid!s}, name: {name!s}")
                else:
                    print("- voice entry:", v)
            except Exception as e:
                print("Error printing voice entry:", e, "raw:", v)
    # stop after first successful attempt
    break