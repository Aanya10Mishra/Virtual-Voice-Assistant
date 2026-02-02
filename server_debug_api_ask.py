from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import base64
import os
from dotenv import load_dotenv

# Load .env
load_dotenv()

# Import assistant utilities
from assistant_fixed import init_clients, transcribe_bytes, get_llm_response, synthesize_speech_bytes

app = Flask(__name__, static_folder="static", static_url_path="/")
CORS(app)

# Initialize clients
try:
    groq_client, eleven_client, hf_inference = init_clients()
except Exception as e:
    print(f"Failed to initialize API clients: {e}")
    raise

@app.route("/")
def index():
    return send_from_directory("static", "index.html")

@app.route("/api/ask", methods=["POST"])
def api_ask():
    audio_file = request.files.get("audio")
    text_override = request.form.get("text")

    print("----- /api/ask called -----")
    try:
        if audio_file:
            audio_bytes = audio_file.read()
            print(f"Received audio bytes: {len(audio_bytes)} bytes")
            transcription = transcribe_bytes(groq_client, audio_bytes)
        elif text_override:
            transcription = text_override
            print("Received text override.")
        else:
            print("No audio or text provided.")
            return jsonify({"error": "no audio or text provided"}), 400

        print("Transcription result:", repr(transcription))

        # LLM via Hugging Face
        assistant_text = ""
        try:
            assistant_text = get_llm_response(groq_client, hf_inference, transcription)
            print("Assistant text:", repr(assistant_text))
        except Exception as e:
            print("Error while getting LLM response:", type(e), e)

        # TTS
        audio_base64 = ""
        try:
            tts_bytes = synthesize_speech_bytes(eleven_client, assistant_text) if eleven_client else b""
            print("TTS bytes length:", len(tts_bytes))
            if tts_bytes:
                audio_base64 = base64.b64encode(tts_bytes).decode("utf-8")
        except Exception as e:
            print("TTS error:", type(e), e)

        resp = {
            "transcription": transcription,
            "assistant_text": assistant_text,
            "audio_base64": audio_base64
        }
        print("Response JSON keys:", {k: (len(v) if isinstance(v, (str, bytes)) else type(v)) for k, v in resp.items()})
        print("----- /api/ask finished -----")
        return jsonify(resp)
    except Exception as outer_e:
        print("Unexpected server error in /api/ask:", type(outer_e), outer_e)
        return jsonify({"error": "internal server error"}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=True)