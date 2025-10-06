#!/usr/bin/env python3
"""
Debug script to test job URL extraction
"""

from selenium.webdriver.common.by import By
from app import IndeedScraper
import json

def debug_url_extraction():
    """Debug the job URL extraction process"""
    print("🔍 Debugging Job URL Extraction")
    print("=" * 50)

    # Load config
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
    except:
        print("❌ Could not load config.json")
        return

    # Initialize scraper
    scraper = IndeedScraper(config=config)

    print("✅ Scraper initialized")

    # Setup driver for testing
    if not scraper.setup_driver():
        print("❌ Could not setup driver")
        return

    try:
        # Navigate to Indeed
        scraper.driver.get("https://www.indeed.com")

        # Search for jobs
        search_params = config['JOB_FILTERS']
        keyword_param = '+'.join(search_params['keywords'])
        location_param = search_params['location'].replace(' ', '+')
        search_url = f"https://www.indeed.com/jobs?q={keyword_param}&l={location_param}"

        print(f"🔍 Navigating to: {search_url}")
        scraper.driver.get(search_url)

        # Wait for results
        import time
        time.sleep(5)

        print("✅ Page loaded successfully")

    except Exception as e:
        print(f"❌ Error during debugging: {e}")
    finally:
        if scraper.driver:
            scraper.driver.quit()

if __name__ == "__main__":
    debug_url_extraction()
