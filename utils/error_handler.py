import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

import logging
import functools
import time
from config import LOG_FILE

# ============================================
# LOGGING SETUP - Sari errors yahan save hongi
# ============================================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),   # File mein save
        logging.StreamHandler()           # Terminal mein bhi dikhao
    ]
)
logger = logging.getLogger(__name__)


# ============================================
# RETRY DECORATOR
# Agar request fail ho toh automatically retry karo
# ============================================
def retry(max_attempts=3, delay_seconds=5):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            attempts = 0
            while attempts < max_attempts:
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    attempts += 1
                    if attempts == max_attempts:
                        logger.error(f"FAILED after {max_attempts} attempts: {e}")
                        return None
                    logger.warning(f"Attempt {attempts} failed: {e}. Retrying in {delay_seconds}s...")
                    time.sleep(delay_seconds)
        return wrapper
    return decorator


# ============================================
# COMMON ERRORS AUR UNKA SOLUTION
# ============================================
def handle_scraping_error(error, url):
    error_msg = str(error)

    if "403" in error_msg or "blocked" in error_msg.lower():
        logger.error(f"BLOCKED by Amazon: {url}")
        logger.info("Solution: User-Agent change karo ya proxy use karo")
        return "blocked"

    elif "404" in error_msg:
        logger.error(f"Product NOT FOUND: {url}")
        logger.info("Solution: URL check karo - product removed ho sakta hai")
        return "not_found"

    elif "ConnectionError" in error_msg or "Timeout" in error_msg:
        logger.error(f"NETWORK ERROR: {url}")
        logger.info("Solution: Internet connection check karo")
        return "network_error"

    elif "NoneType" in error_msg or "AttributeError" in error_msg:
        logger.error(f"PARSING ERROR - HTML structure change ho gayi: {url}")
        logger.info("Solution: Scraper.py mein selectors update karo")
        return "parsing_error"

    else:
        logger.error(f"UNKNOWN ERROR: {error} | URL: {url}")
        return "unknown_error"
