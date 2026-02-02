import os
import io
import base64

# These imports assume the same SDKs you used. If method names differ, adapt accordingly.
import groq
from elevenlabs.client import ElevenLabs

# Initialize clients and return them for server usage
def init_clients():
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
    if not GROQ_API_KEY or not ELEVENLABS_API_KEY:
        raise EnvironmentError("GROQ_API_KEY and ELEVENLABS_API_KEY must be set in the environment")

    try:
        groq_client = groq.Groq(api_key=GROQ_API_KEY)
    except Exception as e:
        raise RuntimeError(f"Failed to initialize Groq client: {e}")

    try:
        eleven_client = ElevenLabs(api_key=ELEVENLABS_API_KEY)
    except Exception as e:
        raise RuntimeError(f"Failed to initialize ElevenLabs client: {e}")

    return groq_client, eleven_client

def transcribe_bytes(groq_client, audio_bytes, filename="input.wav"):
    """
    Transcribe raw audio bytes using Groq's audio transcription API.
    Returns plain text transcription.
    """
    try:
        # Many SDKs accept a tuple (filename, bytes). If your SDK expects a file-like,
        # send io.BytesIO(audio_bytes) or adapt this call to your installed SDK.
        transcription = groq_client.audio.transcriptions.create(
            file=(filename, audio_bytes),
            model="whisper-large-v3",
            response_format="text"
        )

        # If the SDK returns a dict/object, extract text safely:
        if isinstance(transcription, str):
            return transcription
        if hasattr(transcription, "text"):
            return transcription.text
        # If it's a dict with 'text' or 'transcription'
        if isinstance(transcription, dict):
            for key in ("text", "transcription", "content"):
                if key in transcription:
                    return transcription[key]
        # Fallback: string representation
        return str(transcription)
    except Exception as e:
        print("Transcription error:", e)
        return ""

# Basic conversational history handling
conversation_history = [
    {"role": "system", "content": "You are a helpful and concise voice assistant. Respond naturally and briefly."}
]
# keep a bounded history to avoid long context growth
MAX_HISTORY_MESSAGES = 30

def get_llm_response(groq_client, user_text):
    """
    Calls Groq chat to get assistant reply.
    """
    global conversation_history
    if not user_text:
        return "Sorry, I didn't catch that."

    conversation_history.append({"role": "user", "content": user_text})
    # Bound history
    if len(conversation_history) > MAX_HISTORY_MESSAGES:
        # keep system message + last (MAX_HISTORY_MESSAGES-1) messages
        conversation_history = [conversation_history[0]] + conversation_history[-(MAX_HISTORY_MESSAGES-1):]

    try:
        chat_completion = groq_client.chat.completions.create(
            messages=conversation_history,
            model="llama3-8b-8192"
        )
        # Defensive extraction
        choice = None
        if hasattr(chat_completion, "choices") and chat_completion.choices:
            choice = chat_completion.choices[0]
            if hasattr(choice, "message") and hasattr(choice.message, "content"):
                response_text = choice.message.content
            elif isinstance(choice, dict) and "message" in choice and "content" in choice["message"]:
                response_text = choice["message"]["content"]
            else:
                response_text = str(choice)
        elif isinstance(chat_completion, dict) and "choices" in chat_completion and chat_completion["choices"]:
            response_text = chat_completion["choices"][0]["message"]["content"]
        else:
            response_text = str(chat_completion)

        # Append assistant's reply to history
        conversation_history.append({"role": "assistant", "content": response_text})
        return response_text
    except Exception as e:
        print("LLM error:", e)
        return "Sorry, I had trouble processing that."

def synthesize_speech_bytes(eleven_client, text, voice_id="Adam", model_id="eleven_multilingual_v2"):
    """
    Converts text to speech and returns raw audio bytes.
    Adjust this function if your ElevenLabs SDK uses a different interface.
    """
    if not text:
        return b""

    try:
        # Try common method names. If your SDK uses another, change accordingly.
        # Example with a .text_to_speech.generate or .text_to_speech.convert returning bytes
        if hasattr(eleven_client, "text_to_speech") and hasattr(eleven_client.text_to_speech, "convert"):
            audio = eleven_client.text_to_speech.convert(
                text=text,
                voice_id=voice_id,
                model_id=model_id
            )
            # audio might already be bytes or a file-like; convert to bytes
            if isinstance(audio, (bytes, bytearray)):
                return bytes(audio)
            if hasattr(audio, "read"):
                return audio.read()
            # fallback to str->bytes
            return str(audio).encode("utf-8")
        # Alternative method name: generate
        elif hasattr(eleven_client, "generate"):
            result = eleven_client.generate(text=text, voice=voice_id)
            if isinstance(result, (bytes, bytearray)):
                return bytes(result)
            if hasattr(result, "raw"):
                return result.raw
            return str(result).encode("utf-8")
        else:
            raise RuntimeError("Could not find a suitable text-to-speech method on ElevenLabs client")
    except Exception as e:
        print("TTS exception:", e)
        raise