# MeetScribe

**MeetScribe** is a Google Meet AI bot that autonomously joins meetings, captures audio, transcribes, diarizes speakers, and generates structured AI summaries using Gemini 1.5 Pro.

---

## Architecture Overview

```mermaid
graph TD
    User([User]) -->|Inputs Meet URL| Frontend(Next.js App)
    Frontend -->|POST /api/bot/launch| API(FastAPI Backend)
    
    subgraph "Backend Pipeline (LangGraph)"
        API --> BotNode(Playwright joined as bot)
        BotNode --> RecordNode(PulseAudio + FFmpeg)
        RecordNode --> WhisperNode(Whisper Transcription)
        WhisperNode --> DiarizeNode(pyannote Speaker Labels)
        DiarizeNode --> GeminiNode(Gemini 1.5 Pro Summarization)
        GeminiNode --> StorageNode(Firestore & Cloud Storage)
    end
    
    StorageNode --> Frontend
    API -.->|SSE Status Updates| Frontend
```

## Setup Instructions

### Prerequisites
1. Dedicated Google account for the Bot (`meetscribe-bot@gmail.com`). 
2. Google Gemini API key.
3. HuggingFace token (accept terms for `pyannote/speaker-diarization-3.1`).
4. Google Cloud project with Storage and Firestore enabled, and a service account JSON.
5. Firebase project (can be the same GCP project) with Auth enabled.

### Local Development

1. Setup environment variables:
Create `.env` inside `backend/`:
```env
GEMINI_API_KEY=your_key
BOT_GOOGLE_EMAIL=meetscribe-bot@gmail.com
BOT_GOOGLE_PASSWORD=your_pass
HUGGINGFACE_TOKEN=hf_...
GCS_BUCKET_NAME=your_bucket
GOOGLE_APPLICATION_CREDENTIALS=/absolute/path/to/firebase-service-account.json
```

Create `.env.local` inside `frontend/`:
```env
NEXT_PUBLIC_API_URL=http://localhost:8080
NEXT_PUBLIC_FIREBASE_API_KEY=...
# (Standard Firebase config vars)
```

2. Run Docker Compose:
```bash
docker-compose up --build
```
The app will be available at `http://localhost:3000`.

### Generative AI Usage
- **Gemini 1.5 Pro**: Used at the end of the transcription pipeline to extract structured JSON containing a TL;DR, key decisions, action items, semantic sentiment, and a participant list based purely on speech analysis.
- **Whisper**: Used for speech-to-text.
- **pyannote.audio**: Used for isolating and clustering unique speakers.

### Known Limitations
- Google Meet may occasionally block headless browsers or show Captchas. The Playwright stealth plugin circumvents most basic checks, but warming up the bot account manually is recommended.
- Free tier Cloud Run instances have maximum execution timeouts (usually 60 mins), so meetings longer than 1 hour require specialized queue workers or longer instance timeout configurations.
