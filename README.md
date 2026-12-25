
# 🎬 Multilingual AI Video Assistant

An AI-powered video analysis platform that transforms YouTube videos and local video/audio files into multilingual transcripts, translations, summaries, actionable insights, and interactive AI conversations.

## 🚀 Features

- **Video Input:** Process YouTube URLs and local video/audio files.
- **Multilingual Transcription:** Transcribe spoken content using Groq Whisper.
- **Automatic Language Detection:** Detect the original spoken language or select it manually.
- **AI Translation:** Translate transcripts into your preferred language, including Hindi, English, Hinglish and more.
- **AI Title Generation:** Automatically generate meaningful video titles.
- **Smart Summarization:** Generate concise summaries of long videos.
- **Action Item Extraction:** Identify tasks and actionable points.
- **Decision Extraction:** Extract important decisions from video content.
- **Open Questions:** Identify unanswered questions.
- **Chat with Your Video:** Ask questions about processed video content using Retrieval-Augmented Generation (RAG).
- **Transcript Downloads:** Save generated transcripts and analysis.

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | HTML, CSS, JavaScript |
| AI Transcription | Groq Whisper |
| AI Language Model | Groq |
| AI Framework | LangChain |
| Vector Database | ChromaDB |
| Embeddings | Sentence Transformers |
| Audio Processing | Pydub, FFmpeg |
| Video Download | yt-dlp |
| Configuration | Python Dotenv |

## 📁 Project Structure

```text
AI_PRO/
│
├── backend/
│   └── web_app.py
│
├── core/
│   ├── __init__.py
│   ├── llm.py
│   ├── transcriber.py
│   ├── translator.py
│   ├── summarize.py
│   ├── extractor.py
│   ├── rag_engine.py
│   └── vector_store.py
│
├── frontend/
│   ├── index.html
│   └── assets/
│       ├── styles.css
│       └── app.js
│
├── utils/
│   ├── __init__.py
│   └── audio_preprocessor.py
│
├── uploads/
├── downloads/
├── vector_db/
│
├── main.py
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/AI_PRO.git
cd AI_PRO
```

### 2. Create a Virtual Environment

**Windows:**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Install FFmpeg

FFmpeg is required for audio and video processing.

Download: https://ffmpeg.org/download.html

Verify installation:

```bash
ffmpeg -version
```

### 5. Configure Environment Variables

Create a `.env` file in the project root.

```env
GROQ_API_KEY=your_groq_api_key
GROQ_CHAT_MODEL=your_supported_groq_chat_model
GROQ_WHISPER_MODEL=whisper-large-v3
```

Get your API key from:

https://console.groq.com/

**Important:** Never upload your `.env` file or expose API keys publicly.

### 6. Run the Website

Start the FastAPI backend:

```bash
python -m uvicorn backend.web_app:app --reload
```

Open the website:

http://127.0.0.1:8000

API Documentation:

http://127.0.0.1:8000/docs

## 🔄 How It Works

```text
YouTube URL / Local Video
          |
          v
    Audio Extraction
          |
          v
  Multilingual Transcription
          |
          v
    AI Translation
          |
          v
   Video Title Generation
          |
          v
    AI Summarization
          |
          v
   Information Extraction
          |
          v
   Action Items / Decisions
          |
          v
      Open Questions
          |
          v
   Vector Database Creation
          |
          v
     Chat with Your Video
```

## 🌍 Supported Languages

- Hindi
- English
- Bengali
- Tamil
- Telugu
- Marathi
- Gujarati
- Punjabi
- Urdu
- Spanish
- French
- German
- Japanese
- Chinese
- Arabic
- Russian
- Portuguese
- Korean
- Italian
- Dutch
- Turkish
- Indonesian
- Vietnamese
- Thai
- Swahili

Language availability and transcription accuracy depend on the AI services used.

## 🔐 Security

- Store API keys in environment variables.
- Never commit `.env` to GitHub.
- Exclude virtual environments and generated media from version control.
- Validate uploaded files before processing.
- Never expose private API credentials in frontend JavaScript.

## ☁️ Deployment

The application can be deployed using Python-compatible hosting platforms such as Render.

**Example Start Command:**

```bash
uvicorn backend.web_app:app --host 0.0.0.0 --port $PORT
```

Free hosting services may have limitations on RAM, CPU, execution time and persistent storage.

## 🧪 Development Status

This project is under active development.

Features and integrations should be tested with actual videos and API credentials before production deployment.

## 👨‍💻 Author

**AI_PRO – Multilingual AI Video Assistant**

Built with Python, FastAPI, LangChain and Groq.

## 📄 License

Choose and add an appropriate open-source license before distributing this project.
