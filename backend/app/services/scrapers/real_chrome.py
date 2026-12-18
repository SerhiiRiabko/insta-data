"""A real, headed Chromium driven by undetected-chromedriver - for store
sites behind a Cloudflare challenge that every Playwright configuration
fails (АТБ since 2026-08, Сільпо since ~2026-11; see atb_scraper.py).

On the server there is no physical display: the browser runs on the
virtual one `Xvfb :99`, a pm2 process (`xvfb`), with `DISPLAY=:99` in the
`insta-data-backend` environment. Selenium is synchronous - call these
from a worker thread (`asyncio.to_thread`).
"""

import logging
import re
import subprocess
import threading
import time
from contextlib import contextmanager
from typing import Optional

logger = logging.getLogger(__name__)

# undetected-chromedriver auto-detects the installed Chrome/Chromium's major
# version to fetch a matching chromedriver, but the snap-packaged chromium
# on the VPS reports a version its patcher can't parse reliably - so we read
# it ourselves. It used to be pinned (151); the snap auto-updates (159 by
# 2026-12) and the pin silently broke every ATB scrape.
CHROME_BINARY = "/usr/bin/chromium-browser"

CHALLENGE_TITLES = ("just a moment", "attention required", "один момент")


def chrome_major_version(binary: str = CHROME_BINARY) -> Optional[int]:
    """Major version of the installed Chromium ("Chromium 159.0.8154.58
    snap" -> 159), or None to let undetected-chromedriver guess."""
    try:
        out = subprocess.run([binary, "--version"], capture_output=True, text=True, timeout=30).stdout
    except Exception as e:
        logger.warning(f"Could not read the Chromium version of {binary}: {e}")
        return None
    match = re.search(r"(\d+)\.\d+\.\d+", out)
    return int(match.group(1)) if match else None


# One real Chrome at a time. The orchestrator runs every store's scraper at
# once, and two undetected-chromedriver launches in parallel patch the same
# shared driver binary and kill each other's session ("Remote end closed
# connection", then every later page fails) - seen on 2026-12-18 when АТБ
# and Сільпо both needed it: АТБ got 1 category of 16. Holding this lock for
# a whole store's scrape makes them run one after the other instead.
_chrome_lock = threading.Lock()


@contextmanager
def real_chrome_session():
    """`with real_chrome_session() as driver:` - waits for any other store's
    real-Chrome scrape to finish, then yields a fresh driver and always
    quits it."""
    with _chrome_lock:
        driver = open_driver()
        try:
            yield driver
        finally:
            try:
                driver.quit()
            except Exception as e:
                logger.warning(f"Chrome did not quit cleanly: {e}")


def open_driver():
    import undetected_chromedriver as uc

    options = uc.ChromeOptions()
    options.add_argument("--window-size=1366,768")
    return uc.Chrome(options=options, browser_executable_path=CHROME_BINARY, version_main=chrome_major_version())


def is_challenge(title: str) -> bool:
    return any(marker in (title or "").lower() for marker in CHALLENGE_TITLES)


def wait_for(driver, css: str, timeout: float = 20) -> bool:
    """Polls until `css` matches something (the Cloudflare challenge clears
    on its own in a real browser within a few seconds)."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        if driver.find_elements("css selector", css):
            return True
        time.sleep(0.5)
    return False
