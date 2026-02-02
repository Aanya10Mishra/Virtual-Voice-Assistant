import os
import groq
from elevenlabs.client import ElevenLabs
from tavily import TavilyClient

# --- Initialization --- #
def init_clients():
    GROQ_API_KEY = os.getenv("GROQ_API_KEY")
    ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
    TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")

    if not GROQ_API_KEY:
        raise EnvironmentError("GROQ_API_KEY must be set.")

    # Groq client
    try:
        groq_client = groq.Groq(api_key=GROQ_API_KEY)
        print("Groq client initialized.")
    except Exception as e:
        raise RuntimeError(f"Failed to initialize Groq client: {e}")

    # ElevenLabs (optional)
    eleven_client = None
    if ELEVENLABS_API_KEY:
        try:
            eleven_client = ElevenLabs(api_key=ELEVENLABS_API_KEY)
            print("ElevenLabs client initialized.")
        except Exception as e:
            print("Warning: failed to initialize ElevenLabs client:", e)

    # Tavily for web search (optional)
    tavily_client = None
    if TAVILY_API_KEY:
        try:
            tavily_client = TavilyClient(api_key=TAVILY_API_KEY)
            print("Tavily client initialized.")
        except Exception as e:
            print("Warning: failed to initialize Tavily client:", e)

    return groq_client, eleven_client, tavily_client

# --- Transcription --- #
def transcribe_bytes(groq_client, audio_bytes, filename="input.wav"):
    if not groq_client:
        return ""

    try:
        transcription = groq_client.audio.transcriptions.create(
            file=(filename, audio_bytes),
            model="whisper-large-v3",
            response_format="text"
        )
        if isinstance(transcription, str):
            return transcription
        if hasattr(transcription, "text"):
            return transcription.text
        return str(transcription)
    except Exception as e:
        print("Transcription error:", e)
        return ""

# --- Web Search --- #
def search_web(tavily_client, query):
    """Search the web for real-time information."""
    if not tavily_client:
        return None
    
    try:
        response = tavily_client.search(query=query, max_results=3)
        results = response.get("results", [])
        if results:
            # Format results for the LLM
            formatted = []
            for r in results[:3]:
                formatted.append(f"- {r.get('title', '')}: {r.get('content', '')[:200]}")
            return "\n".join(formatted)
        return None
    except Exception as e:
        print("Search error:", e)
        return None

# --- Check if query needs real-time info --- #
def needs_realtime_info(text):
    """Detect if the user is asking for real-time information."""
    keywords = [
        "today", "now", "current", "latest", "recent", "news",
        "weather", "price", "score", "happening", "update",
        "who is", "what is", "when is", "where is",
        "2024", "2025", "2026", "this year", "this month", "this week",
        "right now", "live", "trending", "stock", "crypto"
    ]
    text_lower = text.lower()
    return any(keyword in text_lower for keyword in keywords)

# --- Conversation history --- #
conversation_history = [
    {"role": "system", "content": """You are a helpful and concise voice assistant. Respond naturally and briefly.
When provided with search results, use them to give accurate, up-to-date information.
Always mention if information comes from a web search."""}
]
MAX_HISTORY_MESSAGES = 20

# --- LLM via Groq with Real-Time Search --- #
def get_llm_response(groq_client, tavily_client, user_text):
    """Uses Groq for LLM response with optional web search."""
    global conversation_history
    
    if not user_text:
        return "Sorry, I didn't catch that."
    
    if not groq_client:
        return "Sorry, the assistant is not configured."

    # Check if we need real-time info
    search_results = None
    if tavily_client and needs_realtime_info(user_text):
        print(f"Searching web for: {user_text}")
        search_results = search_web(tavily_client, user_text)

    # Build the message with search context if available
    if search_results:
        user_message = f"""User question: {user_text}

Here is relevant real-time information from the web:
{search_results}

Please answer the user's question using this information."""
    else:
        user_message = user_text

    conversation_history.append({"role": "user", "content": user_message})
    
    # Keep history bounded
    if len(conversation_history) > MAX_HISTORY_MESSAGES:
        conversation_history = [conversation_history[0]] + conversation_history[-(MAX_HISTORY_MESSAGES-1):]

    try:
        chat_completion = groq_client.chat.completions.create(
            messages=conversation_history,
            model="llama-3.1-8b-instant",
        )
        
        response_text = chat_completion.choices[0].message.content
        conversation_history.append({"role": "assistant", "content": response_text})
        
        return response_text
        
    except Exception as e:
        print("Groq LLM error:", e)
        return "Sorry, I had trouble processing that."

# --- ElevenLabs TTS --- #
def synthesize_speech_bytes(eleven_client, text, voice_id=None, model_id="eleven_multilingual_v2"):
    if not text:
        return b""
    if eleven_client is None:
        raise RuntimeError("ElevenLabs client is not configured.")

    env_voice = os.getenv("ELEVENLABS_VOICE_ID")
    if voice_id is None:
        voice_id = env_voice

    try:
        audio_obj = None
        if hasattr(eleven_client, "text_to_speech") and hasattr(eleven_client.text_to_speech, "convert"):
            audio_obj = eleven_client.text_to_speech.convert(text=text, voice_id=voice_id, model_id=model_id)
        elif hasattr(eleven_client, "generate"):
            audio_obj = eleven_client.generate(text=text, voice=voice_id)
        else:
            raise RuntimeError("No supported ElevenLabs TTS method found")

        if isinstance(audio_obj, (bytes, bytearray)):
            return bytes(audio_obj)
        if hasattr(audio_obj, "read"):
            return audio_obj.read()
        if hasattr(audio_obj, "__iter__") and not isinstance(audio_obj, (str, bytes, bytearray)):
            chunks = []
            for part in audio_obj:
                if isinstance(part, dict):
                    if "detail" in part or "error" in part:
                        raise RuntimeError(f"ElevenLabs error: {part!r}")
                    for k in ("audio", "data", "chunk"):
                        if k in part and isinstance(part[k], (bytes, bytearray)):
                            chunks.append(bytes(part[k]))
                            break
                elif isinstance(part, (bytes, bytearray)):
                    chunks.append(bytes(part))
            return b"".join(chunks)
        return str(audio_obj).encode("utf-8")

    except RuntimeError:
        raise
    except Exception as e:
        raise RuntimeError(f"ElevenLabs TTS failed: {e}") from e