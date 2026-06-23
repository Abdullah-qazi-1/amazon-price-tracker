import schedule
import time
import os
from datetime import datetime

from config import PRODUCTS, CHECK_INTERVAL_HOURS, PRICE_DROP_THRESHOLD
from scraper.scraper import scrape_all_products
from utils.excel_report import save_to_csv, generate_excel_report, get_previous_price
from utils.graph import generate_price_graph
from utils.email_alert import send_price_alert, send_daily_report
from utils.error_handler import logger


# ============================================
# MAIN TRACKER
# Yeh sab kuch coordinate karta hai
# ============================================

def run_tracker():
    """Ek complete tracking cycle chalao"""

    logger.info(f"\n{'='*50}")
    logger.info(f"Tracker Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"{'='*50}")

    # Step 1: Scrape karo
    logger.info("Step 1: Scraping products...")
    scraped_data = scrape_all_products(PRODUCTS)

    if not scraped_data:
        logger.error("No data scraped! Kal dobara try karega.")
        return

    # Step 2: Price comparison & alerts
    logger.info("Step 2: Checking price changes...")
    for product in scraped_data:
        old_price = get_previous_price(product['name'])

        if old_price:
            price_drop = (old_price - product['price']) / old_price

            if price_drop >= PRICE_DROP_THRESHOLD:
                logger.info(f"PRICE DROP DETECTED: {product['name']} - {price_drop*100:.1f}% drop!")
                send_price_alert(
                    product['name'],
                    old_price,
                    product['price'],
                    product['url']
                )

    # Step 3: Save data
    logger.info("Step 3: Saving data...")
    save_to_csv(scraped_data)

    # Step 4: Generate Excel
    logger.info("Step 4: Generating Excel report...")
    generate_excel_report(scraped_data)

    # Step 5: Generate Graph
    logger.info("Step 5: Generating price graph...")
    generate_price_graph()

    # Step 6: Daily report (sirf subah 9 baje)
    current_hour = datetime.now().hour
    if current_hour == 9:
        logger.info("Step 6: Sending daily report...")
        send_daily_report(scraped_data)

    logger.info(f"Cycle Complete! Next check in {CHECK_INTERVAL_HOURS} hours.")
    logger.info(f"{'='*50}\n")


def main():
    """Program start karo"""

    # Folders banao agar na hon
    os.makedirs('data', exist_ok=True)
    os.makedirs('output', exist_ok=True)
    os.makedirs('logs', exist_ok=True)

    print("""
    ╔══════════════════════════════════════╗
    ║     Amazon Price Tracker v1.0        ║
    ║     by Abdullah                      ║
    ╚══════════════════════════════════════╝
    """)

    # Pehle ek baar turant chalao
    logger.info("Running initial check...")
    run_tracker()

    # Schedule karo - har X ghante mein
    schedule.every(CHECK_INTERVAL_HOURS).hours.do(run_tracker)

    logger.info(f"Scheduler started - checking every {CHECK_INTERVAL_HOURS} hours")
    logger.info("Press Ctrl+C to stop\n")

    # Chalta raho
    while True:
        schedule.run_pending()
        time.sleep(60)  # Har minute check karo


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logger.info("Tracker stopped by user.")
