#!/usr/bin/env python3
"""
Test script to verify all dependencies and WebDriver functionality
"""

def test_dependencies():
    """Test all required packages"""
    print("🔍 Testing Dependencies...")

    packages = [
        ('selenium', 'Selenium WebDriver'),
        ('pandas', 'Pandas DataFrames'),
        ('webdriver_manager', 'Chrome WebDriver Manager'),
        ('dotenv', 'Environment Variables'),
        ('requests', 'HTTP Requests'),
        ('bs4', 'Beautiful Soup HTML Parser'),
        ('lxml', 'XML/HTML Parser')
    ]

    all_passed = True

    for module, description in packages:
        try:
            __import__(module)
            print(f"✅ {description}")
        except ImportError:
            print(f"❌ {description}")
            all_passed = False

    return all_passed

def test_webdriver():
    """Test Chrome WebDriver functionality"""
    print("\n🌐 Testing Chrome WebDriver...")

    try:
        from selenium import webdriver
        from selenium.webdriver.chrome.service import Service
        from selenium.webdriver.chrome.options import Options
        from webdriver_manager.chrome import ChromeDriverManager

        # Setup headless Chrome for testing
        options = Options()
        options.add_argument('--headless')
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')

        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)

        # Test basic functionality
        driver.get('https://httpbin.org/get')
        print("✅ WebDriver navigation successful")

        driver.quit()
        print("✅ WebDriver cleanup successful")
        return True

    except Exception as e:
        print(f"❌ WebDriver test failed: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 Job Application Automation - Dependency Test")
    print("=" * 50)

    # Test all dependencies
    deps_ok = test_dependencies()

    # Test WebDriver
    webdriver_ok = test_webdriver()

    print("\n" + "=" * 50)

    if deps_ok and webdriver_ok:
        print("🎉 ALL TESTS PASSED!")
        print("✅ Your system is ready for job application automation")
        print("\n💡 Next steps:")
        print("   1. Update config.json with your information")
        print("   2. Place your resume PDF in ./data/master_resume.pdf")
        print("   3. Run: python app.py")
    else:
        print("❌ SOME TESTS FAILED!")
        print("💡 Please check the errors above and ensure all")
        print("   dependencies are properly installed")

if __name__ == "__main__":
    main()
