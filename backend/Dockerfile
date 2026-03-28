FROM python:3.11-slim

# System deps for Playwright + audio
RUN apt-get update && apt-get install -y \
    ffmpeg \
    pulseaudio \
    libsndfile1 \
    wget \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install Playwright browsers
RUN playwright install chromium
RUN playwright install-deps chromium

# Copy application code
COPY . .

# Expose port
EXPOSE 8080

# Start PulseAudio and the app
CMD ["sh", "-c", "pulseaudio --start --exit-idle-time=-1 && uvicorn main:app --host 0.0.0.0 --port 8080"]
