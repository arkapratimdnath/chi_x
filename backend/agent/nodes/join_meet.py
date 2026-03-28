"""Playwright bot node — launches headless Chromium, logs into Google, joins Meet."""
import asyncio
import os
import logging
from playwright.async_api import async_playwright
from playwright_stealth import stealth_async

logger = logging.getLogger(__name__)

GOOGLE_EMAIL = os.environ.get("BOT_GOOGLE_EMAIL", "")
GOOGLE_PASSWORD = os.environ.get("BOT_GOOGLE_PASSWORD", "")
USER_DATA_DIR = "/tmp/chrome_profile"


async def join_meet(state: dict) -> dict:
    """
    Launches Chromium with stealth, logs into Google, joins the Meet.
    Returns updated state with bot_status='recording' and browser references.
    """
    meet_url = state["meet_url"]

    try:
        pw = await async_playwright().start()
        browser = await pw.chromium.launch_persistent_context(
            USER_DATA_DIR,
            headless=True,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--use-fake-ui-for-media-stream",
                "--use-fake-device-for-media-stream",
                "--no-sandbox",
                "--disable-dev-shm-usage",
                "--disable-gpu",
                "--disable-extensions",
            ],
            permissions=["microphone", "camera"],
            ignore_default_args=["--enable-automation"],
        )

        page = browser.pages[0] if browser.pages else await browser.new_page()
        await stealth_async(page)

        # Check if already logged in
        await page.goto("https://accounts.google.com", wait_until="networkidle")
        if "myaccount" not in page.url and "SignOutOptions" not in page.url:
            logger.info("Not logged in — performing Google sign-in")
            await _login_to_google(page, GOOGLE_EMAIL, GOOGLE_PASSWORD)
        else:
            logger.info("Already logged into Google")

        # Navigate to Meet
        logger.info(f"Navigating to Meet: {meet_url}")
        await page.goto(meet_url, wait_until="networkidle")
        await page.wait_for_timeout(3000)

        # Dismiss any permission dialogs
        for dismiss_text in ["Dismiss", "Got it", "OK"]:
            try:
                await page.click(f"text={dismiss_text}", timeout=2000)
            except Exception:
                pass

        # Mute mic and disable camera before joining
        try:
            mic_btn = await page.query_selector('[aria-label*="microphone"]')
            if mic_btn:
                aria_label = await mic_btn.get_attribute("aria-label")
                if aria_label and "Turn off" in aria_label:
                    await mic_btn.click()
                    logger.info("Microphone muted")
        except Exception:
            pass

        try:
            cam_btn = await page.query_selector('[aria-label*="camera"]')
            if cam_btn:
                aria_label = await cam_btn.get_attribute("aria-label")
                if aria_label and "Turn off" in aria_label:
                    await cam_btn.click()
                    logger.info("Camera disabled")
        except Exception:
            pass

        # Click "Join now" or "Ask to join"
        joined = False
        for selector in [
            'button:has-text("Join now")',
            'button:has-text("Ask to join")',
            'button:has-text("Join")',
            '[data-promo-anchor-id="join-button"]',
        ]:
            try:
                await page.click(selector, timeout=5000)
                joined = True
                logger.info(f"Clicked join button: {selector}")
                break
            except Exception:
                continue

        if not joined:
            return {
                **state,
                "error_message": "Could not find a join button on the Meet page",
                "bot_status": "error",
            }

        # Wait for the meeting UI to load
        await page.wait_for_timeout(3000)

        logger.info("Successfully joined the meeting")
        return {
            **state,
            "_browser_context": browser,
            "_page": page,
            "_playwright": pw,
            "bot_status": "recording",
        }

    except Exception as e:
        logger.exception("Error joining meet")
        return {**state, "error_message": f"Failed to join meeting: {str(e)}", "bot_status": "error"}


async def _login_to_google(page, email: str, password: str):
    """Perform Google sign-in via the accounts page."""
    try:
        await page.goto("https://accounts.google.com/signin", wait_until="networkidle")
        await page.wait_for_timeout(1000)

        # Enter email
        await page.fill('input[type="email"]', email)
        await page.click('#identifierNext button, button:has-text("Next")')
        await page.wait_for_timeout(2000)

        # Enter password
        await page.fill('input[type="password"]', password)
        await page.click('#passwordNext button, button:has-text("Next")')
        await page.wait_for_timeout(3000)

        logger.info("Google sign-in completed")
    except Exception as e:
        logger.exception("Error during Google sign-in")
        raise RuntimeError(f"Google sign-in failed: {str(e)}") from e
