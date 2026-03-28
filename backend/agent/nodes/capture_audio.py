"""Audio capture and meeting leave nodes — PulseAudio virtual sink + FFmpeg."""
import subprocess
import asyncio
import logging
import os
import signal

logger = logging.getLogger(__name__)

# Default recording duration: 2 hours max
MAX_RECORDING_SECONDS = int(os.environ.get("MAX_RECORDING_SECONDS", "7200"))


async def capture_audio(state: dict) -> dict:
    """
    Sets up PulseAudio loopback and starts FFmpeg recording.
    The recording will be stopped by the leave_meet node.
    """
    session_id = state["session_id"]
    output_path = f"/tmp/audio_{session_id}.wav"

    try:
        # Ensure PulseAudio is running
        subprocess.run(["pulseaudio", "--check"], capture_output=True)
        pa_check = subprocess.run(["pulseaudio", "--check"], capture_output=True)
        if pa_check.returncode != 0:
            subprocess.run(
                ["pulseaudio", "--start", "--exit-idle-time=-1"],
                capture_output=True,
            )
            await asyncio.sleep(1)

        # Create virtual sink (idempotent — ignore errors if already exists)
        subprocess.run(
            ["pactl", "load-module", "module-null-sink", "sink_name=virtual_sink", "sink_properties=device.description=MeetScribe_Virtual_Sink"],
            capture_output=True,
        )

        # Set up loopback from virtual sink to default output
        subprocess.run(
            ["pactl", "load-module", "module-loopback", "source=virtual_sink.monitor", "sink=@DEFAULT_SINK@"],
            capture_output=True,
        )

        # Start FFmpeg recording from virtual sink monitor
        ffmpeg_proc = subprocess.Popen(
            [
                "ffmpeg", "-y",
                "-f", "pulse",
                "-i", "virtual_sink.monitor",
                "-ar", "16000",         # 16kHz for Whisper
                "-ac", "1",             # mono
                "-acodec", "pcm_s16le",
                "-t", str(MAX_RECORDING_SECONDS),  # Max duration safety
                output_path,
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )

        logger.info(f"FFmpeg recording started — PID={ffmpeg_proc.pid}, output={output_path}")

        return {
            **state,
            "_ffmpeg_proc": ffmpeg_proc,
            "audio_file_path": output_path,
            "bot_status": "recording",
        }

    except Exception as e:
        logger.exception("Audio capture setup failed")
        return {**state, "error_message": f"Audio capture error: {str(e)}", "bot_status": "error"}


async def leave_meet(state: dict) -> dict:
    """
    Clicks the leave button, terminates FFmpeg recording, and closes browser.
    """
    page = state.get("_page")
    ffmpeg_proc = state.get("_ffmpeg_proc")
    browser = state.get("_browser_context")
    pw = state.get("_playwright")

    try:
        # Leave the call
        if page:
            for selector in [
                '[aria-label="Leave call"]',
                'button:has-text("Leave call")',
                '[data-tooltip="Leave call"]',
                'button[aria-label*="Leave"]',
            ]:
                try:
                    await page.click(selector, timeout=3000)
                    logger.info("Clicked leave call button")
                    break
                except Exception:
                    continue
            await asyncio.sleep(1)

        # Stop FFmpeg gracefully (send SIGINT for clean file closure)
        if ffmpeg_proc:
            try:
                ffmpeg_proc.send_signal(signal.SIGINT)
                ffmpeg_proc.wait(timeout=10)
                logger.info("FFmpeg recording stopped gracefully")
            except subprocess.TimeoutExpired:
                ffmpeg_proc.kill()
                ffmpeg_proc.wait()
                logger.warning("FFmpeg killed after timeout")

        # Close browser
        if browser:
            await browser.close()
            logger.info("Browser context closed")

        if pw:
            await pw.stop()
            logger.info("Playwright stopped")

        # Verify audio file exists and has content
        audio_path = state.get("audio_file_path", "")
        if audio_path and os.path.exists(audio_path):
            size = os.path.getsize(audio_path)
            logger.info(f"Audio file size: {size} bytes")
            if size < 1000:
                return {
                    **state,
                    "error_message": "Audio file too small — recording may have failed",
                    "bot_status": "error",
                }
        else:
            return {
                **state,
                "error_message": f"Audio file not found: {audio_path}",
                "bot_status": "error",
            }

        return {**state, "bot_status": "processing"}

    except Exception as e:
        logger.exception("Error leaving meeting")
        return {**state, "error_message": f"Leave meeting error: {str(e)}", "bot_status": "error"}
