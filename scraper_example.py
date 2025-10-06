#!/usr/bin/env python3
"""
Example usage of the improved IndeedScraper class with robust selectors
"""

from app import IndeedScraper

def main():
    """Example of using the improved IndeedScraper with robust selectors"""
    print("🤖 Improved IndeedScraper Usage Example")
    print("=======================================")
    print("Now with robust selectors and multiple fallback strategies!")

    # Initialize scraper with search parameters
    scraper = IndeedScraper(
        keyword="python developer",
        location="San Francisco, CA"
    )

    print(f"\n🔍 Starting robust job scraping for '{scraper.keyword}' in '{scraper.location}'...")
    print("✓ Using multiple fallback strategies for unstable selectors")
    print("✓ Dynamic element detection for Indeed's changing DOM")
    print("✓ Robust pagination handling")
    print("✓ Human-like delays (1-3 seconds) to avoid detection")

    # Scrape jobs (default: 3 pages)
    success = scraper.scrape_jobs(max_pages=2)  # Using 2 pages for demo

    if success:
        # Get scraping statistics
        stats = scraper.get_scraping_stats()
        print(f"\n📊 Robust Scraping Statistics:")
        print(f"   • Total jobs scraped: {stats['total_jobs']}")
        print(f"   • Unique companies: {stats['unique_companies']}")
        print(f"   • Unique locations: {stats['unique_locations']}")
        print(f"   • Jobs with salary info: {stats['jobs_with_salary']}")

        # Get the DataFrame
        jobs_df = scraper.get_scraped_data()
        print(f"\n📋 Sample job listings (first 3):")
        print(jobs_df[['job_title', 'company_name', 'location']].head(3))

        print(f"\n✅ Robust job scraping completed!")
        print(f"📁 Data saved to 'job_listings.csv'")
        print(f"📋 Check 'indeed_scraping.log' for detailed logs")
    else:
        print("❌ Robust scraping failed. Check 'indeed_scraping.log' for details.")
        print("💡 This could be due to network issues, Indeed changes, or blocking.")

if __name__ == "__main__":
    main()
