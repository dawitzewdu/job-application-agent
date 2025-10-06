#!/usr/bin/env python3
"""
Complete workflow example: Scrape jobs and apply to them
"""

from app import IndeedScraper
import json
import time

def main():
    """Complete workflow: scrape jobs then apply to top results"""
    print("🔄 Complete Job Search & Application Workflow")
    print("============================================")

    # Load config
    try:
        with open('config.json', 'r') as f:
            config = json.load(f)
    except FileNotFoundError:
        print("❌ config.json not found")
        return

    # Initialize scraper
    scraper = IndeedScraper(config=config)

    print("📋 Configuration loaded:")
    print(f"   • Search keywords: {config['JOB_FILTERS']['keywords']}")
    print(f"   • Location: {config['JOB_FILTERS']['location']}")
    print(f"   • User: {config['PERSONAL_DATA']['full_name']}")

    # Step 1: Scrape jobs
    print("
🔍 Step 1: Scraping job listings..."    success = scraper.scrape_jobs(max_pages=2)

    if not success:
        print("❌ Job scraping failed")
        return

    # Get scraped data
    jobs_df = scraper.get_scraped_data()
    print(f"✅ Found {len(jobs_df)} jobs")

    # Step 2: Apply to top jobs
    print("
🚀 Step 2: Applying to top jobs..."    max_applications = min(3, len(jobs_df))  # Apply to top 3 or all available

    for i in range(max_applications):
        job = jobs_df.iloc[i]
        job_url = job['application_url']

        print(f"\n📝 Applying to: {job['job_title']} at {job['company_name']}")

        # Apply to the job
        apply_success = scraper.apply_to_job(job_url)

        if apply_success:
            print("   ✅ Application process started"        else:
            print("   ❌ Failed to start application"

        # Wait between applications
        if i < max_applications - 1:
            print("   ⏳ Waiting 10 seconds before next application...")
            time.sleep(10)

    print("
🎉 Workflow Complete!"    print("📊 Summary:"    print(f"   • Scraped: {len(jobs_df)} jobs")
    print(f"   • Applied to: {max_applications} jobs")
    print(f"   • Screenshots: review/ folder")
    print(f"   • Logs: indeed_scraping.log")

if __name__ == "__main__":
    main()
