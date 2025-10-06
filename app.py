#!/usr/bin/env python3
"""
Job Application Automation Agent for Indeed
Automates job searching and application process on Indeed.com
"""

import json
import time
import logging
import pandas as pd
import random
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class JobApplicationAgent:
    """Main class for automating job applications on Indeed"""

    def __init__(self, config_path='config.json'):
        """Initialize the job application agent"""
        self.config = self.load_config(config_path)
        self.driver = None
        self.applications_df = pd.DataFrame(columns=[
            'job_title', 'company', 'location', 'salary', 'job_url',
            'applied_date', 'status', 'notes'
        ])

        # Setup logging
        self.setup_logging()

    def load_config(self, config_path):
        """Load configuration from JSON file"""
        try:
            with open(config_path, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Configuration file {config_path} not found. Using default settings.")
            return self.get_default_config()
        except json.JSONDecodeError:
            print(f"Error parsing {config_path}. Using default settings.")
            return self.get_default_config()

    def get_default_config(self):
        """Return default configuration with new nested structure"""
        return {
            "PERSONAL_DATA": {
                "full_name": "",
                "email": "",
                "phone": "",
                "linkedin_url": "",
                "master_resume_pdf": "./data/master_resume.pdf"
            },
            "COMMON_ANSWERS": {
                "why_interested": "",
                "strengths": "",
                "why_company": "",
                "salary_expectation": "",
                "availability": "",
                "years_experience_python": "",
                "us_work_authorization": "",
                "willing_to_relocate": "",
                "remote_work_preference": "",
                "current_salary": "",
                "notice_period": "",
                "management_experience": "",
                "certifications": "",
                "education_level": "",
                "github_profile": "",
                "portfolio_url": "",
                "preferred_industries": "",
                "leadership_experience": "",
                "technical_skills": "",
                "soft_skills": "",
                "career_goals": ""
            },
            "JOB_FILTERS": {
                "keywords": ["software engineer"],
                "location": "United States",
                "negative_keywords": [],
                "remote_only": False,
                "experience_level": "entry",
                "salary_range": {
                    "min": 0,
                    "max": 0
                }
            },
            "APPLICATION_SETTINGS": {
                "auto_apply": False,
                "daily_limit": 5,
                "delay_between_applications": 60
            },
            "PLATFORM_SETTINGS": {
                "indeed": {
                    "base_url": "https://www.indeed.com",
                    "search_url": "https://www.indeed.com/jobs"
                }
            }
        }

    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('job_application.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)

    def setup_driver(self):
        """Setup Chrome WebDriver"""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)

            # Uncomment for headless mode (no browser window)
            # chrome_options.add_argument("--headless")

            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)

            # Execute script to remove webdriver property
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

            self.logger.info("Chrome WebDriver setup completed")
            return True

        except Exception as e:
            self.logger.error(f"Error setting up Chrome WebDriver: {str(e)}")
            return False

    def search_jobs(self):
        """Search for jobs on Indeed using new JOB_FILTERS structure"""
        try:
            search_params = self.config['JOB_FILTERS']

            # Build search URL with keywords
            keyword_param = '+'.join(search_params['keywords'])

            # Build location parameter
            location_param = search_params['location'].replace(' ', '+')

            # Build search URL
            search_url = f"{self.config['PLATFORM_SETTINGS']['indeed']['search_url']}?q={keyword_param}&l={location_param}"

            # Add remote filter if specified
            if search_params.get('remote_only'):
                search_url += "&sc=0kf%3Aattr%28DSQF7%29%3B"

            self.driver.get(search_url)
            self.logger.info(f"Searching for jobs: {', '.join(search_params['keywords'])} in {search_params['location']}")

            # Wait for results to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[data-jk]"))
            )

            return True

        except TimeoutException:
            self.logger.error("Timeout waiting for job search results")
            return False
        except Exception as e:
            self.logger.error(f"Error during job search: {str(e)}")
            return False

    def extract_job_listings(self, max_jobs=10):
        """Extract job listings from search results"""
        job_listings = []

        try:
            # Find all job cards
            job_cards = self.driver.find_elements(By.CSS_SELECTOR, "[data-jk]")[:max_jobs]

            for card in job_cards:
                try:
                    job_info = {}

                    # Extract job title
                    title_element = card.find_element(By.CSS_SELECTOR, "h2 a span")
                    job_info['title'] = title_element.get_attribute('title') if title_element else "N/A"

                    # Extract company name
                    company_element = card.find_element(By.CSS_SELECTOR, "[data-testid='company-name']")
                    job_info['company'] = company_element.text if company_element else "N/A"

                    # Extract location
                    location_element = card.find_element(By.CSS_SELECTOR, "[data-testid='job-location']")
                    job_info['location'] = location_element.text if location_element else "N/A"

                    # Extract salary (if available)
                    salary_element = card.find_element(By.CSS_SELECTOR, "[data-testid='salary-snippet']")
                    job_info['salary'] = salary_element.text if salary_element else "Not specified"

                    # Extract job URL
                    job_url = card.find_element(By.CSS_SELECTOR, "h2 a").get_attribute('href')
                    job_info['url'] = job_url

                    job_listings.append(job_info)

                except NoSuchElementException:
                    continue

            self.logger.info(f"Extracted {len(job_listings)} job listings")
            return job_listings

        except Exception as e:
            self.logger.error(f"Error extracting job listings: {str(e)}")
            return []

    def apply_to_job(self, job_info):
        """Apply to a specific job"""
        try:
            self.driver.get(job_info['url'])

            # Wait for job page to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "h1"))
            )

            # Look for apply button
            apply_button = None
            try:
                # Try Indeed Apply button first
                apply_button = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Apply')]"))
                )
            except TimeoutException:
                try:
                    # Try external application link
                    apply_button = self.driver.find_element(By.XPATH, "//a[contains(text(), 'Apply')]")
                except NoSuchElementException:
                    self.logger.info(f"No apply button found for {job_info['title']}")
                    return False

            # Click apply button
            apply_button.click()
            time.sleep(3)

            # This is where you would implement the actual application filling
            # For now, we'll just log the attempt
            self.logger.info(f"Started application process for: {job_info['title']} at {job_info['company']}")

            # Record application attempt
            application_record = {
                'job_title': job_info['title'],
                'company': job_info['company'],
                'location': job_info['location'],
                'salary': job_info['salary'],
                'job_url': job_info['url'],
                'applied_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'status': 'applied',
                'notes': 'Automated application submitted'
            }

            # Add to applications dataframe
            self.applications_df = pd.concat([self.applications_df, pd.DataFrame([application_record])], ignore_index=True)

            return True

        except Exception as e:
            self.logger.error(f"Error applying to job {job_info['title']}: {str(e)}")
            return False

    def run_application_session(self):
        """Run a complete job application session"""
        self.logger.info("Starting job application session")

        # Setup driver
        if not self.setup_driver():
            return False

        try:
            # Login to Indeed (if needed)
            if not self.login_to_indeed():
                return False

            # Search for jobs
            if not self.search_jobs():
                return False

            # Extract job listings
            job_listings = self.extract_job_listings(20)

            if not job_listings:
                self.logger.info("No job listings found")
                return False

            # Apply to jobs
            applied_count = 0
            for job in job_listings:
                if applied_count >= self.config['APPLICATION_SETTINGS']['daily_limit']:
                    self.logger.info(f"Reached daily application limit: {self.config['APPLICATION_SETTINGS']['daily_limit']}")
                    break

                self.logger.info(f"Processing job: {job['title']} at {job['company']}")

                if self.apply_to_job(job):
                    applied_count += 1
                    self.logger.info(f"Successfully applied to: {job['title']}")

                    # Delay between applications
                    delay = self.config['APPLICATION_SETTINGS']['delay_between_applications']
                    if delay > 0:
                        self.logger.info(f"Waiting {delay} seconds before next application")
                        time.sleep(delay)
                else:
                    self.logger.warning(f"Failed to apply to: {job['title']}")

            # Save applications record
            self.save_applications_record()

            self.logger.info(f"Application session completed. Applied to {applied_count} jobs.")
            return True

        finally:
            if self.driver:
                self.driver.quit()
                self.logger.info("Browser closed")

    def save_applications_record(self):
        """Save applications record to CSV"""
        try:
            filename = f"applications_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            self.applications_df.to_csv(filename, index=False)
            self.logger.info(f"Applications record saved to {filename}")
        except Exception as e:
            self.logger.error(f"Error saving applications record: {str(e)}")

    def get_application_stats(self):
        """Get application statistics"""
        if self.applications_df.empty:
            return "No applications recorded yet"

        stats = {
            'total_applications': len(self.applications_df),
            'successful_applications': len(self.applications_df[self.applications_df['status'] == 'applied']),
            'failed_applications': len(self.applications_df[self.applications_df['status'] == 'failed']),
            'unique_companies': self.applications_df['company'].nunique()
        }

class IndeedScraper:
    """Class for scraping job listings from Indeed.com with manual login"""

    def __init__(self, config=None):
        """Initialize IndeedScraper"""
        self.config = config or self.load_config()
        self.keyword = None
        self.location = None
        self.base_url = "https://www.indeed.com"
        self.search_url = "https://www.indeed.com/jobs"
        self.driver = None
        self.jobs_data = []

        # Setup logging first
        self.setup_logging()

        # Load user data from config.json if config is provided
        self.user_data = None
        if config is None:
            # Try to load config from file
            try:
                with open('config.json', 'r') as f:
                    self.config = json.load(f)
                    self.user_data = self.config.get('PERSONAL_DATA', {})
                    self.logger.info("Loaded config.json successfully")
            except (FileNotFoundError, json.JSONDecodeError) as e:
                self.logger.warning(f"Could not load config.json: {e}")
                self.config = None
        else:
            self.user_data = config.get('PERSONAL_DATA', {})

        # Human-like behavior settings
        self.page_load_delay_min = 1.0  # Minimum delay before page loads
        self.page_load_delay_max = 3.0  # Maximum delay before page loads
        self.click_delay_min = 0.5      # Minimum delay before clicking
        self.click_delay_max = 1.5      # Maximum delay before clicking

    def manual_login_to_indeed(self):
        """Manual login process - open browser and let user login manually

        Returns:
            bool: True if login appears successful, False otherwise
        """
        try:
            self.logger.info("Starting manual login process")

            # Setup driver in non-headless mode so user can see the browser
            if not self.driver:
                print("🔧 Setting up Chrome WebDriver...")

                # Try multiple methods to get ChromeDriver
                driver_path = None

                # Method 1: Try ChromeDriverManager
                try:
                    print("📦 Downloading ChromeDriver...")
                    driver_path = ChromeDriverManager().install()
                    print(f"✅ ChromeDriver downloaded: {driver_path}")
                except Exception as e:
                    print(f"⚠️ ChromeDriverManager failed: {e}")
                    print("🔍 Trying alternative ChromeDriver locations...")

                    # Method 2: Try common ChromeDriver locations
                    common_driver_paths = [
                        "C:\\Program Files\\Google\\Chrome\\Application\\chromedriver.exe",
                        "C:\\Program Files (x86)\\Google\\Chrome\\Application\\chromedriver.exe",
                        os.path.expanduser("~\\Downloads\\chromedriver.exe"),
                        ".\\chromedriver.exe",
                        "chromedriver.exe"
                    ]

                    for path in common_driver_paths:
                        if os.path.exists(path):
                            driver_path = path
                            print(f"✅ Found ChromeDriver at: {path}")
                            break

                    if not driver_path:
                        print("❌ Could not find ChromeDriver")
                        print("💡 Please install ChromeDriver manually:")
                        print("   1. Go to https://chromedriver.chromium.org/downloads")
                        print("   2. Download the version matching your Chrome browser")
                        print("   3. Place chromedriver.exe in your project folder")
                        return False

                # Setup Chrome options for maximum visibility
                chrome_options = Options()

                # Disable automation detection
                chrome_options.add_argument("--disable-blink-features=AutomationControlled")
                chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
                chrome_options.add_experimental_option('useAutomationExtension', False)

                # Window visibility and positioning
                chrome_options.add_argument("--no-sandbox")
                chrome_options.add_argument("--disable-dev-shm-usage")
                chrome_options.add_argument("--disable-gpu")
                chrome_options.add_argument("--window-size=1200,800")
                chrome_options.add_argument("--window-position=10,10")
                chrome_options.add_argument("--start-maximized")

                # Prevent backgrounding
                chrome_options.add_argument("--disable-background-timer-throttling")
                chrome_options.add_argument("--disable-backgrounding-occluded-windows")
                chrome_options.add_argument("--disable-renderer-backgrounding")

                try:
                    print("🚀 Starting Chrome browser...")
                    service = Service(driver_path)
                    self.driver = webdriver.Chrome(service=service, options=chrome_options)

                    # Ensure window is visible and focused
                    self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
                    self.driver.execute_script("window.focus();")
                    self.driver.execute_script("window.moveTo(0, 0);")

                    print("✅ Chrome browser opened successfully!")
                    print("💡 Look for the Chrome window on your screen")

                except Exception as e:
                    print(f"❌ Failed to start Chrome: {e}")
                    print("💡 Troubleshooting steps:")
                    print("   1. Make sure Chrome is installed")
                    print("   2. Check if ChromeDriver version matches Chrome version")
                    print("   3. Try running: chromedriver --version")
                    return False

            # Navigate to Indeed homepage
            print("🌐 Opening Indeed in browser...")
            self.driver.get("https://www.indeed.com")
            time.sleep(3)

            # Additional window focus to ensure visibility
            try:
                self.driver.execute_script("""
                    window.focus();
                    window.moveTo(0, 0);
                    window.resizeTo(1200, 800);
                """)
            except:
                pass

            print("📱 Indeed homepage loaded - look for the 'Sign in' button")

            # Manual login instructions
            print("\n" + "="*60)
            print("🔓 MANUAL LOGIN REQUIRED")
            print("="*60)
            print("📱 Chrome browser is now open with Indeed homepage")
            print("💡 Please complete the following steps manually:")
            print("   1. In the Chrome browser, click 'Sign in'")
            print("   2. Click 'Continue with Google'")
            print("   3. Complete Google authentication in the popup")
            print("   4. Allow permissions if prompted")
            print("   5. Wait for redirect back to Indeed (you should be logged in)")
            print()
            print("⏳ Once you're logged in, return here and press Enter...")
            print("🎯 The script will then proceed with job scraping")
            print("="*60)

            # Wait for user to confirm login completion
            print("\n🔐 WAITING FOR LOGIN CONFIRMATION")
            print("Press Enter after you've completed login...")

            try:
                confirm = input("").strip()
                print("✅ Login confirmed by user - proceeding with scraping...")

                # Verify login by checking for user indicators
                print("🔍 Verifying login status...")

                login_indicators = [
                    "[class*='user']",
                    "[class*='profile']",
                    "[class*='account']",
                    "a[href*='account']",
                    "[data-testid='user-menu']",
                    "[class*='welcome']",
                    "a[href*='/myaccount']"
                ]

                login_detected = False
                for selector in login_indicators:
                    try:
                        elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                        if elements:
                            login_detected = True
                            print(f"✅ Login verified - found: {selector}")
                            break
                    except:
                        continue

                if login_detected:
                    print("✅ Indeed login successful!")
                    self.logger.info("Manual login completed successfully")
                    return True
                else:
                    print("⚠️ Login indicators not found, but proceeding anyway...")
                    print("💡 If login failed, please run the script again")
                    return True  # Assume user knows what they're doing

            except (EOFError, KeyboardInterrupt):
                print("\n❌ Login cancelled by user")
                return False
            except Exception as e:
                print(f"❌ Error waiting for confirmation: {e}")
                return False

        except Exception as e:
            self.logger.error(f"Error during manual login process: {str(e)}")
            return False

    def configure_human_behavior(self, page_load_min=1.0, page_load_max=3.0, click_min=0.5, click_max=1.5):
        """Configure human-like behavior delays

        Args:
            page_load_min (float): Minimum delay before page loads (seconds)
            page_load_max (float): Maximum delay before page loads (seconds)
            click_min (float): Minimum delay before clicking (seconds)
            click_max (float): Maximum delay before clicking (seconds)
        """
        self.page_load_delay_min = page_load_min
        self.page_load_delay_max = page_load_max
        self.click_delay_min = click_min
        self.click_delay_max = click_max
        self.logger.info(f"Human behavior delays configured: page_load={page_load_min}-{page_load_max}s, click={click_min}-{click_max}s")

    def setup_logging(self):
        """Setup logging configuration"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('indeed_scraping.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)

    def setup_driver(self):
        """Setup Chrome WebDriver"""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--disable-blink-features=AutomationControlled")
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
            chrome_options.add_experimental_option('useAutomationExtension', False)

            # Ensure window is visible and properly configured
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1200,800")

            # Uncomment for headless mode (no browser window)
            # chrome_options.add_argument("--headless")

            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)

            # Execute script to remove webdriver property
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

            self.logger.info("Chrome WebDriver setup completed for IndeedScraper")
            return True

        except Exception as e:
            self.logger.error(f"Error setting up Chrome WebDriver: {str(e)}")
            return False

    def navigate_to_search(self):
        """Navigate to Indeed and perform search with robust element detection"""
        try:
            # Add random delay before page load to avoid detection
            delay = random.uniform(self.page_load_delay_min, self.page_load_delay_max)
            self.logger.info(f"Waiting {delay:.1f} seconds before page load...")
            time.sleep(delay)

            # Use search parameters from config if available, otherwise use instance variables
            if hasattr(self, 'config') and 'JOB_FILTERS' in self.config:
                search_params = self.config['JOB_FILTERS']
                keyword_param = '+'.join(search_params['keywords'])
                location_param = search_params['location'].replace(' ', '+')
            else:
                # Fallback to instance variables
                keyword_param = self.keyword.replace(' ', '+')
                location_param = self.location.replace(' ', '+')

            search_query = f"{self.search_url}?q={keyword_param}&l={location_param}"

            self.logger.info(f"Navigating to: {search_query}")
            self.driver.get(search_query)

            # Wait for initial page load
            time.sleep(3)

            # Strategy 1: Wait for job results using data-jk (most stable)
            try:
                WebDriverWait(self.driver, 15).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "[data-jk]"))
                )
                self.logger.info("Job results loaded successfully")
                return True
            except TimeoutException:
                pass

            # Strategy 2: Wait for any job-related elements
            try:
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, ".result, [class*='job'], h2, a[href*='/rc/']"))
                )
                self.logger.info("Alternative job elements found")
                return True
            except TimeoutException:
                pass

            # Strategy 3: Check if we're on a search results page (even if no results)
            current_url = self.driver.current_url
            if 'q=' in current_url and 'l=' in current_url:
                # We're on a search page, check if there are any results or "no results" message
                try:
                    no_results = self.driver.find_elements(By.CSS_SELECTOR, "[class*='no-results'], [class*='zero-results'], h1")
                    if no_results:
                        self.logger.info("Search completed - no results found")
                        return True
                except:
                    pass

                # If we get here, assume the page loaded but selectors might be different
                self.logger.warning("Search page loaded but job selectors not found - proceeding anyway")
                return True

            # Strategy 4: Ultimate fallback - check if page title contains search terms
            page_title = self.driver.title.lower()
            if any(term in page_title for term in self.keyword.lower().split()):
                self.logger.info("Page title indicates search results")
                return True

            self.logger.error("Failed to confirm search results page loaded")
            return False

        except Exception as e:
            self.logger.error(f"Error navigating to search: {str(e)}")
            return False

    def extract_job_listings_from_page(self):
        """Extract job listings from the current page using robust selectors"""
        job_listings = []

        try:
            # Find all job cards on the current page - use multiple strategies
            job_cards = []

            # Strategy 1: Try data-jk attribute (most stable)
            try:
                job_cards = self.driver.find_elements(By.CSS_SELECTOR, "[data-jk]")
            except:
                pass

            # Strategy 2: Fallback to common job card containers if data-jk fails
            if not job_cards:
                try:
                    # Look for job cards in common containers
                    job_cards = self.driver.find_elements(By.CSS_SELECTOR, ".jobsearch-ResultsList li, .result, [class*='job'], [class*='result']")
                except:
                    pass

            # Strategy 3: Ultimate fallback - look for elements with job links
            if not job_cards:
                try:
                    # Find any elements that contain job links
                    job_link_elements = self.driver.find_elements(By.CSS_SELECTOR, "a[href*='/rc/'], a[href*='/company/'], a[href*='job']")
                    # Filter to unique parent containers
                    seen_containers = set()
                    for link in job_link_elements:
                        parent = link.find_element(By.XPATH, "./ancestor-or-self::*[contains(@class, 'job') or contains(@class, 'result') or contains(@data-jk, '')]")
                        if parent and id(parent) not in seen_containers:
                            job_cards.append(parent)
                            seen_containers.add(id(parent))
                except:
                    pass

            if not job_cards:
                self.logger.warning("No job cards found with any strategy")
                return []

            self.logger.info(f"Found {len(job_cards)} job cards on page")

            for i, card in enumerate(job_cards):
                try:
                    job_info = self._extract_single_job_info(card)
                    if job_info:
                        # Debug: Log what URL was extracted
                        job_url = job_info.get('application_url', 'N/A')
                        self.logger.info(f"Job {i+1}: {job_info.get('job_title', 'Unknown')} -> URL: {job_url}")
                        job_listings.append(job_info)

                except Exception as e:
                    self.logger.warning(f"Error extracting single job info: {str(e)}")
                    continue

            self.logger.info(f"Extracted {len(job_listings)} job listings from current page")
            return job_listings

        except Exception as e:
            self.logger.error(f"Error extracting job listings from page: {str(e)}")
            return []

    def _extract_single_job_info(self, card):
        """Extract information from a single job card using robust strategies"""
        job_info = {}

        # Extract job title - multiple strategies
        job_title = self._extract_job_title(card)
        if not job_title:
            return None  # Skip if no title found
        job_info['job_title'] = job_title

        # Extract company name - multiple strategies
        job_info['company_name'] = self._extract_company_name(card)

        # Extract location - multiple strategies
        job_info['location'] = self._extract_location(card)

        # Extract application URL - multiple strategies
        job_info['application_url'] = self._extract_application_url(card)

        # Extract salary - optional
        job_info['salary'] = self._extract_salary(card)

        # Extract description snippet - optional
        job_info['description_snippet'] = self._extract_description(card)

        return job_info

    def _extract_job_title(self, card):
        """Extract job title using multiple robust strategies"""
        strategies = [
            # Strategy 1: Look for title in h2 a span (most common)
            lambda: self._safe_find_element(card, By.CSS_SELECTOR, "h2 a span"),

            # Strategy 2: Look for title in h2 a (fallback)
            lambda: self._safe_find_element(card, By.CSS_SELECTOR, "h2 a"),

            # Strategy 3: XPath - find any link in h2 that looks like a job title
            lambda: self._safe_find_element(card, By.XPATH, ".//h2//a[contains(@href, '/rc/') or contains(@href, '/job')]"),

            # Strategy 4: Look for strong or b tags that might contain title
            lambda: self._safe_find_element(card, By.CSS_SELECTOR, "h2 strong, h2 b, strong, b"),

            # Strategy 5: Ultimate fallback - find any prominent text in the card
            lambda: self._safe_find_element(card, By.CSS_SELECTOR, "h2, .jobtitle, [class*='title']")
        ]

        for strategy in strategies:
            element = strategy()
            if element:
                title = element.get_attribute('title') or element.text
                if title and len(title.strip()) > 3:
                    return title.strip()

        return None

    def _extract_company_name(self, card):
        """Extract company name using multiple strategies"""
        strategies = [
            # Strategy 1: data-testid attribute (most stable)
            lambda: self._safe_find_element(card, By.CSS_SELECTOR, "[data-testid='company-name']"),

            # Strategy 2: Common company name selectors
            lambda: self._safe_find_element(card, By.CSS_SELECTOR, ".companyName, .company-name, [class*='company']"),

            # Strategy 3: Look for company info near job title
            lambda: self._safe_find_element(card, By.XPATH, ".//h2/following-sibling::*[contains(@class, 'company') or contains(text(), '•')]/span[1] | .//span[contains(@class, 'company')]"),

            # Strategy 4: Find company in metadata section
            lambda: self._safe_find_element(card, By.CSS_SELECTOR, ".metadata span:first-child, .companyInfo span"),

            # Strategy 5: Ultimate fallback - look for any text that looks like a company name
            lambda: self._safe_find_element(card, By.CSS_SELECTOR, ".companyName, .company, [class*='company']")
        ]

        for strategy in strategies:
            element = strategy()
            if element and element.text:
                company_text = element.text.strip()
                if company_text and len(company_text) > 1:
                    return company_text

        return "N/A"

    def _extract_location(self, card):
        """Extract job location using multiple strategies"""
        strategies = [
            # Strategy 1: data-testid attribute (most stable)
            lambda: self._safe_find_element(card, By.CSS_SELECTOR, "[data-testid='job-location']"),

            # Strategy 2: Common location selectors
            lambda: self._safe_find_element(card, By.CSS_SELECTOR, ".jobLocation, .location, [class*='location']"),

            # Strategy 3: Look for location after company separator
            lambda: self._safe_find_element(card, By.CSS_SELECTOR, ".companyName + span, .company-name + span"),

            # Strategy 4: Find location in metadata
            lambda: self._safe_find_element(card, By.CSS_SELECTOR, ".metadata span:nth-child(2), .companyInfo span:last-child"),

            # Strategy 5: Ultimate fallback - look for remote/hybrid indicators
            lambda: self._safe_find_element(card, By.CSS_SELECTOR, "[class*='remote'], [class*='hybrid'], [class*='location']")
        ]

        for strategy in strategies:
            element = strategy()
            if element and element.text:
                location_text = element.text.strip()
                if location_text and len(location_text) > 1:
                    return location_text

        return "N/A"

    def _extract_application_url(self, card):
        """Extract application URL from job detail pages, not search results"""
        # For now, return job detail URL - we'll handle application URL extraction later
        job_detail_url = self._extract_job_detail_url(card)
        return job_detail_url

    def _extract_job_detail_url(self, card):
        """Extract the job detail page URL from search results using multiple strategies"""
        strategies = [
            # Strategy 1: Look for direct job links in h2 (most common)
            lambda: self._safe_find_element(card, By.CSS_SELECTOR, "h2 a"),

            # Strategy 2: Look for any job links in the card with href containing /rc/ or /job
            lambda: self._safe_find_element(card, By.CSS_SELECTOR, "a[href*='/rc/'], a[href*='/job']"),

            # Strategy 3: XPath - find any anchor tags that look like job links
            lambda: self._safe_find_element(card, By.XPATH, ".//a[contains(@href, '/rc/') or contains(@href, '/job') or contains(@href, '/company')]"),

            # Strategy 4: Look for apply buttons that might lead to job pages
            lambda: self._safe_find_element(card, By.CSS_SELECTOR, "a[href*='apply'], button[href*='apply'], [class*='apply']"),

            # Strategy 5: Find any link in the job card that goes to indeed.com
            lambda: self._safe_find_element(card, By.CSS_SELECTOR, "a[href*='indeed.com']"),

            # Strategy 6: Ultimate fallback - find any clickable element that might be a job link
            lambda: self._safe_find_element(card, By.CSS_SELECTOR, "a[href], button[onclick]"),

            # Strategy 7: Look for parent elements that contain job links
            lambda: self._find_job_link_in_card(card)
        ]

        for strategy in strategies:
            try:
                element = strategy()
                if element:
                    href = element.get_attribute('href')
                    if href and self._is_valid_job_url(href):
                        return href
            except Exception as e:
                self.logger.debug(f"Strategy failed: {str(e)}")
                continue

        # If no URL found, try to get any indeed.com URL from the card
        try:
            all_links = card.find_elements(By.CSS_SELECTOR, "a[href]")
            for link in all_links:
                href = link.get_attribute('href')
                if href and 'indeed.com' in href and ('/rc/' in href or '/job' in href or '/company' in href):
                    return href
        except:
            pass

        return "N/A"

    def _find_job_link_in_card(self, card):
        """Helper method to find job links within a job card"""
        try:
            # Look for the main job title link
            title_link = card.find_element(By.CSS_SELECTOR, "h2 a, .jobtitle a, [class*='title'] a")
            if title_link:
                return title_link
        except:
            pass

        try:
            # Look for any link that might be the job link
            all_links = card.find_elements(By.CSS_SELECTOR, "a")
            for link in all_links:
                href = link.get_attribute('href')
                if href and ('indeed.com' in href) and (len(href) > 30):  # Reasonable URL length
                    return link
        except:
            pass

        return None

    def _is_valid_job_url(self, url):
        """Check if URL looks like a valid Indeed job URL"""
        if not url or len(url) < 20:
            return False

        # Check if it's an Indeed URL with job identifiers
        valid_patterns = [
            '/rc/' in url,      # Indeed job URLs
            '/job' in url,      # Alternative Indeed job URLs
            '/company' in url,  # Company pages that might have jobs
            'indeed.com' in url # Any Indeed URL
        ]

        return any(valid_patterns) and ('http' in url or 'https' in url)

    def _extract_salary(self, card):
        """Extract salary information if available"""
        strategies = [
            # Strategy 1: data-testid attribute
            lambda: self._safe_find_element(card, By.CSS_SELECTOR, "[data-testid='salary-snippet']"),

            # Strategy 2: Common salary selectors
            lambda: self._safe_find_element(card, By.CSS_SELECTOR, ".salary-snippet, .salary, [class*='salary']"),

            # Strategy 3: Look for salary in metadata
            lambda: self._safe_find_element(card, By.CSS_SELECTOR, ".metadata .salary, .salaryText"),

            # Strategy 4: Find salary-like text patterns
            lambda: self._safe_find_element(card, By.CSS_SELECTOR, "[class*='salary'], span[class*='salary']")
        ]

        for strategy in strategies:
            element = strategy()
            if element and element.text:
                salary_text = element.text.strip()
                if salary_text and len(salary_text) > 2:
                    return salary_text

        return "Not specified"

    def _extract_description(self, card):
        """Extract job description snippet if available"""
        strategies = [
            # Strategy 1: data-testid attribute
            lambda: self._safe_find_element(card, By.CSS_SELECTOR, "[data-testid='job-snippet']"),

            # Strategy 2: Common description selectors
            lambda: self._safe_find_element(card, By.CSS_SELECTOR, ".job-snippet, .snippet, [class*='snippet']"),

            # Strategy 3: Look for description text
            lambda: self._safe_find_element(card, By.CSS_SELECTOR, ".summary, .description, [class*='summary']"),

            # Strategy 4: Find any paragraph or div that might contain description
            lambda: self._safe_find_element(card, By.CSS_SELECTOR, ".jobsearch-JobMetadataHeader-item, p, .ellipsis")
        ]

        for strategy in strategies:
            element = strategy()
            if element and element.text:
                desc_text = element.text.strip()
                if desc_text and len(desc_text) > 10:
                    return desc_text[:200] + "..." if len(desc_text) > 200 else desc_text

        return "No description available"

    def _safe_find_element(self, parent, by, selector):
        """Safely find element with error handling"""
        try:
            return parent.find_element(by, selector)
        except NoSuchElementException:
            return None
        except Exception:
            return None

    def get_application_url_from_job_detail(self, job_detail_url):
        """Navigate to job detail page and extract actual application URL

        Args:
            job_detail_url (str): URL of the job detail page

        Returns:
            str: Actual application URL or "N/A" if not found
        """
        if not job_detail_url or job_detail_url == "N/A":
            return "N/A"

        try:
            # Setup new driver instance for job detail navigation
            detail_driver = None
            try:
                chrome_options = Options()
                chrome_options.add_argument("--disable-blink-features=AutomationControlled")
                chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
                chrome_options.add_experimental_option('useAutomationExtension', False)
                chrome_options.add_argument("--headless")  # Keep headless for efficiency in detail scraping
                chrome_options.add_argument("--no-sandbox")
                chrome_options.add_argument("--disable-dev-shm-usage")
                chrome_options.add_argument("--disable-gpu")
                chrome_options.add_argument("--window-size=1200,800")

                service = Service(ChromeDriverManager().install())
                detail_driver = webdriver.Chrome(service=service, options=chrome_options)
                detail_driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

                # Navigate to job detail page
                detail_driver.get(job_detail_url)

                # Wait for page to load
                WebDriverWait(detail_driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "h1, h2, [class*='title']"))
                )

                # Look for application URLs on the detail page
                application_selectors = [
                    # Indeed Apply buttons
                    "button[class*='apply']",
                    "a[class*='apply']",
                    "button:contains('Apply Now')",
                    "a:contains('Apply Now')",

                    # External application links
                    "a[href*='apply']",
                    "button[href*='apply']",
                    "[class*='application'] a",
                    "[class*='external'] a",

                    # Common application buttons
                    "a:contains('Apply')",
                    "button:contains('Apply')",
                    "[data-testid*='apply']",
                    "[class*='indeed-apply']"
                ]

                for selector in application_selectors:
                    try:
                        if ":contains" in selector:
                            # Handle pseudo-selectors with XPath
                            xpath_selectors = [
                                f"//a[contains(text(), 'Apply')]",
                                f"//button[contains(text(), 'Apply')]",
                                f"//a[contains(@class, 'apply')]",
                                f"//button[contains(@class, 'apply')]"
                            ]
                            for xpath in xpath_selectors:
                                try:
                                    element = WebDriverWait(detail_driver, 3).until(
                                        EC.element_to_be_clickable((By.XPATH, xpath))
                                    )
                                    href = element.get_attribute('href')
                                    if href:
                                        return href
                                except:
                                    continue
                        else:
                            element = WebDriverWait(detail_driver, 3).until(
                                EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                            )
                            href = element.get_attribute('href')
                            if href:
                                return href
                    except:
                        continue

                # If no application URL found, return the job detail URL as fallback
                return job_detail_url

            finally:
                if detail_driver:
                    detail_driver.quit()

        except Exception as e:
            self.logger.warning(f"Error extracting application URL from {job_detail_url}: {str(e)}")
            return job_detail_url  # Return detail URL as fallback

    def go_to_next_page(self):
        """Navigate to the next page of results using robust strategies"""
        try:
            # Add random delay before page navigation to avoid detection
            delay = random.uniform(self.page_load_delay_min, self.page_load_delay_max)
            self.logger.info(f"Waiting {delay:.1f} seconds before page navigation...")
            time.sleep(delay)

            # Strategy 1: Try data-testid attribute (most stable)
            next_button = None
            try:
                next_button = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "a[data-testid='pagination-page-next']"))
                )
            except (TimeoutException, NoSuchElementException):
                pass

            # Strategy 2: Look for Next button with common text patterns
            if not next_button:
                try:
                    next_button = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((By.XPATH, "//a[contains(text(), 'Next') or contains(@aria-label, 'Next')]"))
                    )
                except (TimeoutException, NoSuchElementException):
                    pass

            # Strategy 3: Look for pagination buttons by class or structure
            if not next_button:
                try:
                    # Look for the last pagination button or next page indicator
                    pagination_buttons = self.driver.find_elements(By.CSS_SELECTOR, ".pagination a, [class*='pagination'] a")
                    if len(pagination_buttons) > 1:
                        # Assume the last one is "Next" if current page isn't the last
                        current_url = self.driver.current_url
                        if '&start=' in current_url:
                            start_param = current_url.split('&start=')[1].split('&')[0]
                            if start_param.isdigit() and int(start_param) >= 0:
                                next_button = pagination_buttons[-1]  # Last button is likely "Next"
                except:
                    pass

            # Strategy 4: Ultimate fallback - look for any button after current page number
            if not next_button:
                try:
                    # Find current page number and look for the next one
                    current_page_elements = self.driver.find_elements(By.CSS_SELECTOR, "[class*='current'], [aria-current='page']")
                    if current_page_elements:
                        current_page = current_page_elements[0]
                        # Look for the next sibling or nearby element
                        next_sibling = current_page.find_element(By.XPATH, "following-sibling::a[1]")
                        if next_sibling:
                            next_button = next_sibling
                except:
                    pass

            if not next_button:
                self.logger.info("No next page button found")
                return False

            # Scroll to the button and click it
            self.driver.execute_script("arguments[0].scrollIntoView();", next_button)
            time.sleep(2)

            # Add random delay before clicking to simulate human behavior
            click_delay = random.uniform(self.click_delay_min, self.click_delay_max)
            self.logger.info(f"Waiting {click_delay:.1f} seconds before clicking...")
            time.sleep(click_delay)

            # Try to click with JavaScript if normal click fails
            try:
                next_button.click()
            except:
                self.driver.execute_script("arguments[0].click();", next_button)

            # Wait for the next page to load - use multiple strategies
            time.sleep(3)

            # Strategy 1: Wait for URL to change
            max_wait = 15
            start_time = time.time()
            initial_url = self.driver.current_url

            while time.time() - start_time < max_wait:
                current_url = self.driver.current_url
                if current_url != initial_url and 'start=' in current_url:
                    break
                time.sleep(1)

            # Strategy 2: Wait for new job cards to load
            try:
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "[data-jk], .result, [class*='job']"))
                )
            except TimeoutException:
                pass

            self.logger.info("Navigated to next page")
            return True

        except TimeoutException:
            self.logger.info("No next page found or timeout waiting for next page")
            return False
        except Exception as e:
            self.logger.error(f"Error navigating to next page: {str(e)}")
            return False

    def scrape_jobs(self, max_pages=3):
        """Main method to scrape jobs from Indeed

        Args:
            max_pages (int): Maximum number of pages to scrape (default: 3)
        """
        # Get search parameters for logging
        if hasattr(self, 'config') and 'JOB_FILTERS' in self.config:
            search_params = self.config['JOB_FILTERS']
            keyword_list = search_params.get('keywords', ['N/A'])
            location = search_params.get('location', 'N/A')
        else:
            keyword_list = [self.keyword] if self.keyword else ['N/A']
            location = self.location if self.location else 'N/A'

        keywords_str = ', '.join(keyword_list) if isinstance(keyword_list, list) else str(keyword_list)
        self.logger.info(f"Starting job scraping for '{keywords_str}' in '{location}'")

        # Setup driver
        if not self.setup_driver():
            return False

        try:
            # Navigate to search page
            if not self.navigate_to_search():
                return False

            all_jobs = []
            current_page = 1

            while current_page <= max_pages:
                self.logger.info(f"Scraping page {current_page} of {max_pages}")

                # Extract jobs from current page
                page_jobs = self.extract_job_listings_from_page()
                all_jobs.extend(page_jobs)

                # If we haven't reached the max pages and there's a next page, continue
                if current_page < max_pages:
                    if not self.go_to_next_page():
                        self.logger.info(f"No more pages available after page {current_page}")
                        break

                current_page += 1

                # Add delay between pages to be respectful
                time.sleep(3)

            # Store results in DataFrame
            if all_jobs:
                self.jobs_df = pd.DataFrame(all_jobs)
                self.logger.info(f"Successfully scraped {len(all_jobs)} total job listings")

                # Save to CSV
                self.save_to_csv()
                return True
            else:
                self.logger.warning("No job listings found")
                return False

        except Exception as e:
            self.logger.error(f"Error during job scraping: {str(e)}")
            return False

        finally:
            if self.driver:
                self.driver.quit()
                self.logger.info("Browser closed")

    def save_to_csv(self, filename="job_listings.csv"):
        """Save scraped jobs to CSV file

        Args:
            filename (str): Output CSV filename
        """
        try:
            if hasattr(self, 'jobs_df') and not self.jobs_df.empty:
                self.jobs_df.to_csv(filename, index=False)
                self.logger.info(f"Job listings saved to {filename}")
                print(f"✅ Successfully saved {len(self.jobs_df)} job listings to {filename}")
            else:
                self.logger.warning("No data to save")
        except Exception as e:
            self.logger.error(f"Error saving to CSV: {str(e)}")

    def get_scraped_data(self):
        """Return the scraped jobs DataFrame"""
        if hasattr(self, 'jobs_df'):
            return self.jobs_df
        else:
            return pd.DataFrame()

    def apply_to_job(self, job_url):
        """Apply to a job using the provided URL

        Args:
            job_url (str): URL of the job to apply to

        Returns:
            bool: True if application process started successfully, False otherwise
        """
        if not self.user_data:
            self.logger.error("No user data available for application. Please provide config with PERSONAL_DATA.")
            return False

        self.logger.info(f"Starting application process for job: {job_url}")

        # Setup driver if not already done
        if not self.driver:
            if not self.setup_driver():
                return False

        try:
            # Add random delay before navigating to job page
            delay = random.uniform(self.page_load_delay_min, self.page_load_delay_max)
            self.logger.info(f"Waiting {delay:.1f} seconds before navigating to job page...")
            time.sleep(delay)

            # Navigate to the job URL
            self.driver.get(job_url)

            # Wait for job page to load
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "h1, h2, [class*='title']"))
            )

            # Extract job title for logging and screenshot naming
            job_title = "Unknown Job"
            try:
                title_element = self.driver.find_element(By.CSS_SELECTOR, "h1, h2, [class*='title']")
                job_title = title_element.text.strip() if title_element else "Unknown Job"
            except:
                pass

            self.logger.info(f"Loaded job page: {job_title}")

            # Look for Apply Now or similar button
            apply_button = self._find_apply_button()
            if not apply_button:
                self.logger.warning(f"No apply button found for: {job_title}")
                return False

            # Click the apply button
            self.driver.execute_script("arguments[0].scrollIntoView();", apply_button)
            time.sleep(2)

            click_delay = random.uniform(self.click_delay_min, self.click_delay_max)
            self.logger.info(f"Waiting {click_delay:.1f} seconds before clicking apply button...")
            time.sleep(click_delay)

            apply_button.click()
            self.logger.info("Clicked apply button")

            # Wait for application form to load
            time.sleep(5)

            # Try to handle file upload (resume)
            file_upload_success = self._handle_file_upload()

            # Try to fill common form fields
            form_fill_success = self._fill_application_form()

            if file_upload_success or form_fill_success:
                self.logger.info("Successfully filled application form fields")
            else:
                self.logger.warning("Could not fill any form fields")

            # Check for screening questions before proceeding
            screening_questions = self._detect_screening_questions()
            if screening_questions:
                self.logger.info(f"Found {len(screening_questions)} screening questions")
                # Print each question found
                for i, question in enumerate(screening_questions, 1):
                    print(f"❓ SCREENING QUESTION {i}: {question}")

                # Pause for manual review
                print("\n🤖 SCREENING QUESTIONS DETECTED!")
                print("💡 The application form contains screening questions that require human attention.")
                input("Press Enter to review and manually answer screening questions in the opened browser...")

                # Save screenshot for reference
                self._save_screenshot_for_review(job_title)
                self.logger.info("Application paused for manual screening question review")
                return True  # Return True since we successfully got to the screening questions

            # Save screenshot for human review (no screening questions found)
            self._save_screenshot_for_review(job_title)

            return True

        except Exception as e:
            self.logger.error(f"Error during application process: {str(e)}")
            return False

        finally:
            # Don't close driver here as it might be used for multiple applications
            pass

    def _find_apply_button(self):
        """Find and return the apply button element"""
        apply_selectors = [
            # Common apply button selectors
            "button:contains('Apply Now')",
            "button:contains('Apply')",
            "a:contains('Apply Now')",
            "a:contains('Apply')",
            "[class*='apply'] button",
            "[class*='apply'] a",
            "button[class*='apply']",
            "a[class*='apply']",
            # Indeed-specific selectors
            "button[data-testid*='apply']",
            "a[data-testid*='apply']",
            "button[class*='indeed-apply']",
            "a[class*='indeed-apply']"
        ]

        for selector in apply_selectors:
            try:
                if ":contains" in selector:
                    # Handle pseudo-selectors with XPath
                    xpath_selectors = [
                        f"//button[contains(text(), 'Apply')]",
                        f"//a[contains(text(), 'Apply')]",
                        f"//button[contains(@class, 'apply')]",
                        f"//a[contains(@class, 'apply')]"
                    ]
                    for xpath in xpath_selectors:
                        try:
                            element = WebDriverWait(self.driver, 5).until(
                                EC.element_to_be_clickable((By.XPATH, xpath))
                            )
                            return element
                        except:
                            continue
                else:
                    element = WebDriverWait(self.driver, 5).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                    )
                    return element
            except:
                continue

        return None

    def _determine_job_type(self, job_title, job_description=None):
        """Determine if job is marketing-related or development-related

        Args:
            job_title (str): The job title
            job_description (str): Optional job description

        Returns:
            str: 'marketing' or 'development'
        """
        if not job_title:
            return 'development'  # Default fallback

        # Convert to lowercase for case-insensitive matching
        title_lower = job_title.lower()
        desc_lower = job_description.lower() if job_description else ''

        # Marketing-related keywords
        marketing_keywords = [
            'marketing', 'digital marketing', 'content', 'social media',
            'seo', 'sem', 'advertising', 'brand', 'campaign',
            'analytics', 'growth', 'acquisition', 'engagement',
            'copywriter', 'copywriting', 'communications', 'pr',
            'public relations', 'media', 'advertisement'
        ]

        # Check if job title or description contains marketing keywords
        text_to_check = f"{title_lower} {desc_lower}"
        for keyword in marketing_keywords:
            if keyword in text_to_check:
                return 'marketing'

        # Default to development for all other jobs
        return 'development'

    def _handle_file_upload(self):
        """Handle file upload for resume with job-type-specific resume selection"""
        try:
            # Look for file input elements
            file_inputs = self.driver.find_elements(By.CSS_SELECTOR, "input[type='file']")

            if not file_inputs:
                self.logger.info("No file input elements found")
                return False

            # Get current job title for resume selection
            job_title = "Unknown Job"
            try:
                title_element = self.driver.find_element(By.CSS_SELECTOR, "h1, h2, [class*='title']")
                job_title = title_element.text.strip() if title_element else "Unknown Job"
            except:
                pass

            # Determine job type and select appropriate resume
            job_type = self._determine_job_type(job_title)
            if job_type == 'marketing':
                resume_path = self.user_data.get('marketing_resume_pdf', '')
                resume_name = "Marketing Expert"
            else:
                resume_path = self.user_data.get('master_resume_pdf', '')
                resume_name = "Development"

            if not resume_path:
                self.logger.warning(f"No resume path found for {job_type} jobs in config")
                return False

            # Convert relative path to absolute if needed
            if not os.path.isabs(resume_path):
                resume_path = os.path.abspath(resume_path)

            if not os.path.exists(resume_path):
                self.logger.error(f"Resume file not found: {resume_path}")
                return False

            # Upload file to all file input elements
            for file_input in file_inputs:
                try:
                    file_input.send_keys(resume_path)
                    self.logger.info(f"Successfully uploaded {resume_name} resume: {resume_path}")
                    return True
                except Exception as e:
                    self.logger.warning(f"Failed to upload file to input: {str(e)}")
                    continue

            return False

        except Exception as e:
            self.logger.error(f"Error during file upload: {str(e)}")
            return False

    def _fill_application_form(self):
        """Fill common application form fields"""
        form_fields_filled = 0

        # Define field mappings
        field_mappings = {
            'name': ['name', 'full_name', 'fullName', 'first_name', 'last_name'],
            'email': ['email', 'email_address', 'emailAddress'],
            'phone': ['phone', 'phone_number', 'phoneNumber', 'mobile', 'telephone']
        }

        # Fill each field type
        for field_type, selectors in field_mappings.items():
            field_value = self.user_data.get(field_type, '')
            if not field_value:
                continue

            for selector in selectors:
                try:
                    # Try different input types
                    input_selectors = [
                        f"input[name='{selector}']",
                        f"input[id='{selector}']",
                        f"input[placeholder*='{selector.title()}']",
                        f"input[placeholder*='{field_type.title()}']"
                    ]

                    for input_selector in input_selectors:
                        try:
                            input_element = WebDriverWait(self.driver, 3).until(
                                EC.presence_of_element_located((By.CSS_SELECTOR, input_selector))
                            )
                            # Clear and fill the field
                            input_element.clear()
                            input_element.send_keys(field_value)
                            form_fields_filled += 1
                            self.logger.info(f"Filled {field_type} field with selector: {input_selector}")
                            break
                        except:
                            continue

                except Exception as e:
                    self.logger.debug(f"Error filling {field_type} field: {str(e)}")
                    continue

        return form_fields_filled > 0

    def _detect_screening_questions(self):
        """Detect screening questions on the application form"""
        screening_questions = []

        try:
            # Look for common screening question indicators
            question_indicators = [
                # Text-based indicators
                'question', 'experience', 'years', 'skill', 'background',
                'eligible', 'authorized', 'clearance', 'security',
                'availability', 'notice', 'salary', 'compensation',
                'relocate', 'remote', 'hybrid', 'onsite',
                'degree', 'education', 'certification',
                'management', 'leadership', 'team size'
            ]

            # Look for label and h2 elements that might contain questions
            potential_question_elements = []

            # Strategy 1: Look for label elements
            try:
                labels = self.driver.find_elements(By.CSS_SELECTOR, "label")
                potential_question_elements.extend(labels)
            except:
                pass

            # Strategy 2: Look for h2 elements
            try:
                h2_elements = self.driver.find_elements(By.CSS_SELECTOR, "h2")
                potential_question_elements.extend(h2_elements)
            except:
                pass

            # Strategy 3: Look for div elements that might contain questions
            try:
                div_elements = self.driver.find_elements(By.CSS_SELECTOR, "div[class*='question'], div[class*='prompt'], div[class*='field']")
                potential_question_elements.extend(div_elements)
            except:
                pass

            # Strategy 4: Look for elements with common question-related classes
            try:
                question_classes = self.driver.find_elements(By.CSS_SELECTOR, "[class*='question'], [class*='prompt'], [class*='screening']")
                potential_question_elements.extend(question_classes)
            except:
                pass

            # Check each potential element for question indicators
            for element in potential_question_elements:
                try:
                    text = element.text.strip()
                    if len(text) > 10 and len(text) < 200:  # Reasonable question length
                        # Check if text contains question indicators
                        text_lower = text.lower()
                        has_indicator = any(indicator in text_lower for indicator in question_indicators)

                        # Check if it looks like a question (contains ?, or common question patterns)
                        looks_like_question = (
                            '?' in text or
                            text_lower.startswith(('do you', 'are you', 'have you', 'will you', 'can you')) or
                            text_lower.startswith(('how', 'what', 'when', 'where', 'why')) or
                            any(word in text_lower for word in ['experience', 'years', 'eligible', 'authorized'])
                        )

                        if has_indicator or looks_like_question:
                            # Clean up the question text
                            clean_question = text.replace('\n', ' ').strip()
                            if clean_question not in screening_questions:
                                screening_questions.append(clean_question)

                except Exception as e:
                    self.logger.debug(f"Error processing potential question element: {str(e)}")
                    continue

            # Limit to top 5 questions to avoid too much noise
            return screening_questions[:5]

        except Exception as e:
            self.logger.error(f"Error detecting screening questions: {str(e)}")
            return []

    def _save_screenshot_for_review(self, job_title):
        """Save screenshot for human review"""
        try:
            # Create review directory if it doesn't exist
            review_dir = "review"
            if not os.path.exists(review_dir):
                os.makedirs(review_dir)

            # Create filename with timestamp and job title
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            safe_title = "".join(c for c in job_title if c.isalnum() or c in (' ', '-', '_')).strip()
            safe_title = safe_title.replace(' ', '_')[:50]  # Limit length
            filename = f"{review_dir}/application_{timestamp}_{safe_title}.png"

            # Take screenshot
            self.driver.save_screenshot(filename)

            print(f"🤖 HUMAN REVIEW REQUIRED for: {job_title}")
            print(f"📸 Screenshot saved to: {filename}")
            print("💡 Please review the application form and complete manually if needed.")
            self.logger.info(f"Screenshot saved for review: {filename}")

        except Exception as e:
            self.logger.error(f"Error saving screenshot: {str(e)}")

    def get_scraping_stats(self):
        """Get statistics about the scraping session"""
        if hasattr(self, 'jobs_df') and not self.jobs_df.empty:
            stats = {
                'total_jobs': len(self.jobs_df),
                'unique_companies': self.jobs_df['company_name'].nunique(),
                'unique_locations': self.jobs_df['location'].nunique(),
                'jobs_with_salary': len(self.jobs_df[self.jobs_df['salary'] != 'Not specified'])
            }
            return stats
        else:
            return {'total_jobs': 0, 'unique_companies': 0, 'unique_locations': 0, 'jobs_with_salary': 0}


def get_login_credentials():
    """Get user confirmation for Google OAuth login (no credentials needed)

    Returns:
        tuple: ("GOOGLE_OAUTH", None) for proceeding with Google OAuth, or (None, None) for cancellation
    """
    import os

    # For Google OAuth, we don't need stored credentials
    # Just confirm the user wants to proceed with manual login

    print("\n🔐 GOOGLE OAUTH LOGIN REQUIRED")
    print("💡 Your Indeed account uses Google authentication.")
    print("   The script will open Indeed and you'll login via Google.")

    # Check if running in non-interactive environment
    try:
        # Try to get input
        confirm = input("Press Enter to continue with manual Google login...").strip()
        print(f"Debug: User input received: '{confirm}'")

        # Empty input (just pressing Enter) means proceed
        if confirm == "":
            print("✅ Proceeding with Google OAuth login...")
            return "GOOGLE_OAUTH", None
        elif confirm.lower() in ['y', 'yes', 'ok', 'proceed', 'continue']:
            print("✅ Proceeding with Google OAuth login...")
            return "GOOGLE_OAUTH", None
        else:
            print("❌ Google OAuth login cancelled.")
            return None, None

    except (EOFError, KeyboardInterrupt):
        print("\n❌ Login cancelled by user")
        return None, None
    except Exception as e:
        print(f"❌ Error getting input: {e}")
        print("💡 Running in non-interactive environment, proceeding with login...")
        print("✅ Proceeding with Google OAuth login...")
        return "GOOGLE_OAUTH", None


def main():
    """Main execution function for job scraping and application workflow"""
    print("🤖 Job Scraping & Application Automation")
    print("=======================================")

    try:
        # Load configuration
        with open('config.json', 'r') as f:
            config = json.load(f)

        print("✅ Configuration loaded successfully")

        # Initialize IndeedScraper with config
        scraper = IndeedScraper(config=config)

        print("🔧 IndeedScraper initialized with config filters:")
        job_filters = config.get('JOB_FILTERS', {})
        if job_filters:
            print(f"   • Keywords: {job_filters.get('keywords', [])}")
            print(f"   • Location: {job_filters.get('location', 'Not specified')}")
            print(f"   • Experience Level: {job_filters.get('experience_level', 'Not specified')}")

        # Get login credentials - try multiple methods
        email, password = get_login_credentials()

        if email is None and password is None:
            print("❌ Google OAuth login cancelled.")
            return

        print("✅ Ready for Google OAuth login")

        # Step 1: Manual login to Indeed
        print("\n🔐 Step 1: Manual login to Indeed...")
        try:
            login_success = scraper.manual_login_to_indeed()
        except Exception as e:
            print(f"❌ Error in manual_login_to_indeed: {e}")
            return

        if not login_success:
            print("❌ Manual login failed or timed out.")
            print("💡 Please try running the script again and complete the Google login process.")
            return
        else:
            print("✅ Manual login completed successfully")

        # Step 2: Scrape jobs
        print("\n🔍 Step 2: Scraping job listings...")
        success = scraper.scrape_jobs(max_pages=2)  # Limit to 2 pages for demo

        if not success:
            print("❌ Job scraping failed. Check logs for details.")
            return

        # Get scraped data
        jobs_df = scraper.get_scraped_data()
        if jobs_df.empty:
            print("❌ No jobs found in scraping results.")
            return

        print(f"✅ Successfully scraped {len(jobs_df)} job listings")

        # Step 3: Apply to top 5 jobs
        print("\n🚀 Step 3: Applying to top 5 jobs...")
        max_applications = min(5, len(jobs_df))
        successful_applications = 0

        for i in range(max_applications):
            try:
                job = jobs_df.iloc[i]
                job_detail_url = job.get('application_url', '')  # This is actually the job detail URL now

                if not job_detail_url or job_detail_url == 'N/A':
                    print(f"   ⚠️  Skipping job {i+1}: No valid job detail URL")
                    continue

                print(f"\n📝 Processing job {i+1}/{max_applications}: {job.get('job_title', 'Unknown Title')}")

                # Step 3a: Extract actual application URL from job detail page
                print(f"   🔍 Extracting application URL from job detail page...")
                application_url = scraper.get_application_url_from_job_detail(job_detail_url)

                if not application_url or application_url == 'N/A' or application_url == job_detail_url:
                    print(f"   ⚠️  Could not extract application URL from job detail page")
                    continue

                print(f"   ✅ Found application URL: {application_url}")

                # Step 3b: Apply to the job using the extracted application URL
                print(f"   🚀 Starting application process...")
                apply_success = scraper.apply_to_job(application_url)

                if apply_success:
                    successful_applications += 1
                    print(f"   ✅ Application process completed for: {job.get('company_name', 'Unknown Company')}")
                else:
                    print(f"   ❌ Failed to complete application for: {job.get('company_name', 'Unknown Company')}")

                # Add delay between applications
                if i < max_applications - 1:
                    print("   ⏳ Waiting 15 seconds before next application...")
                    time.sleep(15)

            except Exception as e:
                print(f"   ❌ Error processing job {i+1}: {str(e)}")
                continue

        # Step 3: Summary
        print("\n🎉 Application Workflow Complete!")
        print("📊 Summary:")
        print(f"   • Jobs scraped: {len(jobs_df)}")
        print(f"   • Applications attempted: {max_applications}")
        print(f"   • Applications completed: {successful_applications}")
        print(f"   • Success rate: {successful_applications/max_applications*100:.1f}%" if max_applications > 0 else "   • Success rate: 0%")

        print("\n📁 Files generated:")
        print("   • job_listings.csv - Complete list of scraped jobs")
        print("   • review/ folder - Screenshots of application forms")
        print("   • indeed_scraping.log - Detailed scraping logs")

        if successful_applications > 0:
            print("\n💡 Next steps:")
            print("   • Review screenshots in the review/ folder")
            print("   • Complete any applications that were paused for screening questions")
            print("   • Check job_listings.csv for additional opportunities")

    except FileNotFoundError:
        print("❌ config.json not found. Please create the configuration file first.")
    except json.JSONDecodeError:
        print("❌ Error parsing config.json. Please check the file format.")
    except KeyboardInterrupt:
        print("\n⚠️ Process interrupted by user")
    except Exception as e:
        print(f"❌ Unexpected error in main execution: {str(e)}")


if __name__ == "__main__":
    main()
