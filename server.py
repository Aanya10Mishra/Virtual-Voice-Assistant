from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import base64
import os
from dotenv import load_dotenv

load_dotenv()

from assistant_fixed import init_clients, transcribe_bytes, get_llm_response, synthesize_speech_bytes

app = Flask(__name__, static_folder="static", static_url_path="/")
CORS(app)

# Initialize clients: (groq_client, eleven_client, tavily_client)
try:
    groq_client, eleven_client, tavily_client = init_clients()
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

    if audio_file:
        audio_bytes = audio_file.read()
        transcription = transcribe_bytes(groq_client, audio_bytes)
    elif text_override:
        transcription = text_override
    else:
        return jsonify({"error": "no audio or text provided"}), 400

    # LLM response (now with web search)
    assistant_text = get_llm_response(groq_client, tavily_client, transcription)

    # TTS
    try:
        tts_bytes = synthesize_speech_bytes(eleven_client, assistant_text) if eleven_client else b""
        audio_base64 = base64.b64encode(tts_bytes).decode("utf-8") if tts_bytes else ""
    except Exception as e:
        audio_base64 = ""
        print("TTS error:", e)

    return jsonify({
        "transcription": transcription,
        "assistant_text": assistant_text,
        "audio_base64": audio_base64
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")), debug=True)