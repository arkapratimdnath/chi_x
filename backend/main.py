"""MeetScribe API — FastAPI entrypoint."""
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

from routers import sessions, bot

app = FastAPI(
    title="MeetScribe API",
    description="Google Meet AI Scribe — transcription, diarization, and structured summarization",
    version="1.0.0",
)

# CORS — lock down to your Vercel URL in production
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://localhost:3001",
        "https://*.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(bot.router, prefix="/api/bot")
app.include_router(sessions.router, prefix="/api/sessions")


@app.get("/")
async def root():
    return {
        "name": "MeetScribe API",
        "version": "1.0.0",
        "status": "operational",
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}
