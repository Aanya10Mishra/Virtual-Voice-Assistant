from elevenlabs.client import ElevenLabs
from dotenv import load_dotenv
import os

load_dotenv()
key = os.getenv("ELEVENLABS_API_KEY")
if not key:
    print("No ElevenLabs key found in environment (.env).")
    raise SystemExit(1)

client = ElevenLabs(api_key=key)

def save_audio_from_obj(audio_obj, out_path="test_eleven_output.mp3"):
    # If bytes
    if isinstance(audio_obj, (bytes, bytearray)):
        with open(out_path, "wb") as f:
            f.write(audio_obj)
        return

    # If file-like
    if hasattr(audio_obj, "read"):
        with open(out_path, "wb") as f:
            f.write(audio_obj.read())
        return

    # If iterable/generator
    if hasattr(audio_obj, "__iter__") and not isinstance(audio_obj, (str, bytes, bytearray)):
        with open(out_path, "wb") as f:
            for chunk in audio_obj:
                if isinstance(chunk, (bytes, bytearray)):
                    f.write(chunk)
                elif isinstance(chunk, dict) and "audio" in chunk and isinstance(chunk["audio"], (bytes, bytearray)):
                    f.write(chunk["audio"])
                elif hasattr(chunk, "read"):
                    f.write(chunk.read())
                else:
                    # best effort: string encode
                    f.write(str(chunk).encode("utf-8"))
        return

    # fallback
    with open(out_path, "wb") as f:
        f.write(str(audio_obj).encode("utf-8"))

try:
    audio = client.text_to_speech.convert(text="Hello from ElevenLabs test. This is a streaming test.", voice_id="Adam", model_id="eleven_multilingual_v2")
    print("Audio object type:", type(audio))
    # If it's a generator, print repr for one item
    if hasattr(audio, "__iter__") and not isinstance(audio, (bytes, bytearray, str)):
        # peek at first yielded chunk if possible
        try:
            it = iter(audio)
            first = next(it)
            print("First chunk type:", type(first))
            # reconstruct a new generator: some SDKs provide one-time iterators; restart call to save full stream
            # To be safe, call convert again to get a fresh stream for writing
            audio = client.text_to_speech.convert(text="Hello from ElevenLabs test. This is a streaming test.", voice_id="CwhRBWXzGAHq8TQ4Fs17", model_id="eleven_multilingual_v2")
        except StopIteration:
            pass
        except Exception as e:
            print("Could not peek generator:", e)

    save_audio_from_obj(audio, "test_eleven_output.mp3")
    print("Saved test_eleven_output.mp3")
except Exception as e:
    print("ElevenLabs TTS error:", e)