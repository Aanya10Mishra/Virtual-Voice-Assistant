## 🤖 AI Voice Assistant

A modern, interactive voice assistant web application that uses speech-to-text, AI-powered responses, and text-to-speech to create a natural conversational experience.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-2.0+-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## ✨ Features

- 🎤 **Voice Input** - Click to record your voice message
- ⌨️ **Text Input** - Type messages if you prefer
- 🧠 **AI-Powered Responses** - Uses Groq's Llama 3.1 for intelligent responses
- 🔊 **Voice Output** - Responses are spoken using ElevenLabs TTS
- 🌐 **Real-Time Search** - Optional web search for up-to-date information (Tavily)
- 💬 **Chat History** - Conversation displayed in beautiful chat bubbles
- ✨ **Typing Animation** - Smooth text animation for responses
- 📱 **Responsive Design** - Works on desktop and mobile
- 🎨 **Modern UI** - Dark theme with animated background

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| Backend | Python, Flask |
| Speech-to-Text | Groq (Whisper) |
| LLM | Groq (Llama 3.1) |
| Text-to-Speech | ElevenLabs |
| Web Search | Tavily (optional) |
| Frontend | HTML, CSS, JavaScript |

## 📁 Project Structure

```
virtual-voice-assistant/
├── server.py              # Flask server
├── assistant_fixed.py     # Core assistant logic
├── requirements.txt       # Python dependencies
├── .env                   # API keys (create this)
├── README.md
└── static/
    ├── index.html         # Main UI
    ├── style.css          # Styles
    └── app.js             # Frontend logic
```

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/virtual-voice-assistant.git
cd virtual-voice-assistant
```

### 2. Create Virtual Environment (Optional but Recommended)

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Get API Keys

You'll need API keys from the following services:

| Service | Purpose | Get Key |
|---------|---------|---------|
| **Groq** (Required) | Speech-to-text & LLM | [console.groq.com](https://console.groq.com) |
| **ElevenLabs** (Required) | Text-to-speech | [elevenlabs.io](https://elevenlabs.io) |
| **Tavily** (Optional) | Real-time web search | [tavily.com](https://tavily.com) |

### 5. Create `.env` File

Create a `.env` file in the project root:

```env
# Required
GROQ_API_KEY=your_groq_api_key_here
ELEVENLABS_API_KEY=your_elevenlabs_api_key_here
ELEVENLABS_VOICE_ID=CwhRBWXzGAHq8TQ4Fs17

# Optional - for real-time web search
TAVILY_API_KEY=your_tavily_api_key_here

# Server config
PORT=5000
```

### 6. Run the Server

```bash
python server.py
```

### 7. Open in Browser

Navigate to: [http://localhost:5000](http://localhost:5000)

## 🎤 How to Use

1. **Voice Input**: Click the 🎤 microphone button to start recording. Click again to stop.
2. **Text Input**: Type your message in the text box and press Enter or click ➤.
3. **Suggestions**: Click on suggestion chips for quick prompts.
4. **Clear Chat**: Click 🗑️ to clear the conversation.

### Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `Space` | Start/stop recording (when not typing) |
| `Enter` | Send text message |
| `Escape` | Stop recording |
| `Shift + Enter` | New line in text input |

## 🔧 Configuration

### Available ElevenLabs Voices

| Voice ID | Name |
|----------|------|
| `CwhRBWXzGAHq8TQ4Fs17` | Roger - Laid-Back, Casual |
| `EXAVITQu4vr4xnSDxMaL` | Sarah - Mature, Reassuring |
| `Xb7hH8MSUJpSbSDYk0k2` | Alice - Clear, Engaging |
| `nPczCjzI2devNBz1zQrb` | Brian - Deep, Resonant |
| `cgSgspJ2msm6clMCkdW9` | Jessica - Playful, Bright |

Update `ELEVENLABS_VOICE_ID` in your `.env` to change the voice.

### Groq Models

The assistant uses `llama-3.1-8b-instant` by default. Other available models:

- `llama-3.1-8b-instant` - Fast, good for chat
- `llama-3.3-70b-versatile` - Larger, smarter
- `mixtral-8x7b-32768` - Good balance

## 📦 Requirements

```txt
flask
flask-cors
python-dotenv
groq
elevenlabs
tavily-python
requests
```

## 🔌 API Endpoints

### `GET /`
Serves the main UI.

### `POST /api/ask`
Process voice or text input.

**Request (FormData):**
- `audio` (file): Audio recording (webm format)
- `text` (string): Text message (alternative to audio)

**Response (JSON):**
```json
{
    "transcription": "User's spoken text",
    "assistant_text": "AI response",
    "audio_base64": "Base64 encoded audio response"
}
```

## 🌐 Enabling Real-Time Search

To enable real-time information (weather, news, etc.):

1. Get a free API key from [Tavily](https://tavily.com)
2. Add to your `.env`:
   ```env
   TAVILY_API_KEY=your_key_here
   ```
3. Restart the server

The assistant will automatically search the web when you ask about:
- Current events, news
- Weather
- Prices (stocks, crypto)
- Recent information
- "Today", "now", "latest", etc.

## 🐛 Troubleshooting

### "Microphone access denied"
- Allow microphone permissions in your browser
- Use HTTPS or localhost

### "Sorry, I had trouble processing that"
- Check your API keys in `.env`
- Verify Groq API is working: `python test_groq_llm.py`
- Check server console for errors

### No audio response
- Verify ElevenLabs API key
- Check `ELEVENLABS_VOICE_ID` is valid
- Ensure you have API credits

### CSS not loading
- Verify file structure: `static/style.css`
- Check browser console for 404 errors
- Hard refresh: `Ctrl + Shift + R`

## 🧪 Testing Individual Components

### Test Groq LLM
```bash
python test_groq_llm.py
```

### Test ElevenLabs TTS
```bash
python test_eleven_stream.py
```

### Test Hugging Face (if used)
```bash
python test_hf_new.py
```

## 📝 License

MIT License - feel free to use this project for personal or commercial purposes.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Commit changes: `git commit -m 'Add feature'`
4. Push to branch: `git push origin feature-name`
5. Open a Pull Request

## 🙏 Acknowledgments

- [Groq](https://groq.com) - Fast AI inference
- [ElevenLabs](https://elevenlabs.io) - Natural text-to-speech
- [Tavily](https://tavily.com) - AI-powered search
- [Flask](https://flask.palletsprojects.com) - Python web framework


##  UI of the Application

<img width="1887" height="907" alt="Screenshot 2026-02-02 123310" src="https://github.com/user-attachments/assets/c9dc891a-24b2-4e69-84db-a6d399bc6fa5" />


<img width="1907" height="898" alt="Screenshot 2026-02-02 123646" src="https://github.com/user-attachments/assets/23f617df-7691-4a1b-b2d1-2746e2082c5a" />
