import requests
import random
import time
from utils.error_handler import logger

# ============================================
# ANTI-BLOCK SYSTEM
# Amazon block karta hai - yeh use se bachata hai
# ============================================

# Multiple User Agents - Har request mein alag use hoga
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:109.0) Gecko/20100101 Firefox/121.0",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36",
]


def get_headers():
    """Har request ke liye random headers banao"""
    return {
        "User-Agent": random.choice(USER_AGENTS),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
    }


def make_request(url, max_retries=3):
    """
    Safe request karo Amazon ko
    Problems:
    - Block ho jaye toh: User-Agent change karo
    - Timeout ho jaye toh: Dobara try karo
    - Rate limit ho jaye toh: Wait karo
    """
    for attempt in range(max_retries):
        try:
            # Random delay - bot jaisa na lage
            delay = random.uniform(2, 5)
            logger.info(f"Waiting {delay:.1f}s before request (attempt {attempt+1})")
            time.sleep(delay)

            response = requests.get(
                url,
                headers=get_headers(),
                timeout=15
            )

            # Block check
            if response.status_code == 403:
                logger.warning("Amazon ne block kiya! Waiting 30 seconds...")
                time.sleep(30)
                continue

            # Success
            if response.status_code == 200:
                logger.info(f"Request successful: {url[:50]}...")
                return response

            logger.warning(f"Status code: {response.status_code}")

        except requests.Timeout:
            logger.warning(f"Timeout on attempt {attempt+1}")
            time.sleep(10)

        except requests.ConnectionError:
            logger.error("Internet connection problem!")
            time.sleep(15)

    logger.error(f"All {max_retries} attempts failed for: {url}")
    return None
