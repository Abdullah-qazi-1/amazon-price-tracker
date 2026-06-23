from bs4 import BeautifulSoup
from datetime import datetime
from scraper.anti_block import make_request
from utils.error_handler import logger, handle_scraping_error, retry


# ============================================
# AMAZON SCRAPER
# Product ki info scrape karta hai
# ============================================

@retry(max_attempts=3, delay_seconds=10)
def scrape_product(url, product_name):
    """
    Ek product ka data scrape karo

    Returns:
        dict: Product info ya None agar fail ho
    """
    logger.info(f"Scraping: {product_name}")

    # Request karo
    response = make_request(url)
    if not response:
        return None

    # HTML parse karo
    soup = BeautifulSoup(response.content, 'html.parser')

    try:
        # ---- PRODUCT TITLE ----
        title_element = soup.find('span', {'id': 'productTitle'})
        if not title_element:
            raise AttributeError("Title not found - Amazon structure change ho gayi")
        title = title_element.text.strip()

        # ---- PRICE ----
        # Amazon ke alag alag price selectors hain
        price = None
        price_selectors = [
            ('span', {'class': 'a-price-whole'}),
            ('span', {'id': 'priceblock_ourprice'}),
            ('span', {'id': 'priceblock_dealprice'}),
            ('span', {'class': 'a-offscreen'}),
        ]

        for tag, attrs in price_selectors:
            element = soup.find(tag, attrs)
            if element:
                price_text = element.text.strip()
                # Sirf numbers rakho
                price = float(price_text.replace(',', '').replace('$', '').replace('£', '').strip())
                break

        if not price:
            raise ValueError("Price nahi mili - product out of stock ho sakta hai")

        # ---- RATING ----
        rating = None
        rating_element = soup.find('span', {'class': 'a-icon-alt'})
        if rating_element:
            rating_text = rating_element.text.strip()
            rating = float(rating_text.split(' ')[0])

        # ---- REVIEWS COUNT ----
        reviews = None
        reviews_element = soup.find('span', {'id': 'acrCustomerReviewText'})
        if reviews_element:
            reviews_text = reviews_element.text.strip()
            import re
            numbers_only = re.sub(r'[^\d]', '', reviews_text.split(' ')[0])
            if numbers_only:
                reviews = int(numbers_only)

        # ---- AVAILABILITY ----
        availability = "In Stock"
        avail_element = soup.find('div', {'id': 'availability'})
        if avail_element:
            availability = avail_element.text.strip()

        result = {
            'name': product_name,
            'title': title,
            'price': price,
            'rating': rating,
            'reviews': reviews,
            'availability': availability,
            'url': url,
            'scraped_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'date': datetime.now().strftime('%Y-%m-%d'),
            'time': datetime.now().strftime('%H:%M'),
        }

        logger.info(f"Success! {product_name}: ${price}")
        return result

    except Exception as e:
        error_type = handle_scraping_error(e, url)

        # Parsing error - selectors update karne ki zaroorat
        if error_type == "parsing_error":
            logger.error("Amazon ka HTML structure change ho gaya - selectors update karo!")

        return None


def scrape_all_products(products):
    """
    Saare products scrape karo

    Args:
        products: config.py se product list

    Returns:
        list: Scraped data
    """
    results = []
    failed = []

    for product in products:
        data = scrape_product(product['url'], product['name'])

        if data:
            # Target price check
            if data['price'] <= product.get('target_price', float('inf')):
                data['target_reached'] = True
                logger.info(f"TARGET PRICE REACHED: {product['name']} = ${data['price']}")
            else:
                data['target_reached'] = False

            results.append(data)
        else:
            failed.append(product['name'])
            logger.error(f"FAILED to scrape: {product['name']}")

    # Summary
    logger.info(f"\n{'='*40}")
    logger.info(f"Scraped: {len(results)}/{len(products)} products")
    if failed:
        logger.warning(f"Failed: {', '.join(failed)}")
    logger.info(f"{'='*40}\n")

    return results
