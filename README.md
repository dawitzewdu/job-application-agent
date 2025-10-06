# Job Application Automation Agent

An intelligent Python-based agent that automates job searching and application processes on Indeed.com using Selenium WebDriver.

## Features

- **Automated Job Search**: Searches for jobs based on keywords, location, and preferences
- **Intelligent Application**: Automatically fills out applications with your information
- **Progress Tracking**: Keeps track of all applications in CSV format
- **Configurable Settings**: Easy configuration through JSON and environment variables
- **Chrome WebDriver Support**: Uses Chrome WebDriver for reliable automation
- **Logging and Monitoring**: Comprehensive logging for debugging and monitoring

## Installation

### Prerequisites

- Python 3.8 or higher
- Google Chrome browser
- Internet connection

### Setup Steps

1. **Clone or download the project files**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure your settings**:
   - Copy `.env.example` to `.env` and fill in your credentials:
     ```bash
     cp .env.example .env
     ```
   - Edit `config.json` with your personal information and job search preferences

4. **Setup Chrome WebDriver** (handled automatically by webdriver-manager)

## Configuration

### config.json

The main configuration file contains:

```json
{
  "user_info": {
    "full_name": "Your Full Name",
    "email": "your.email@example.com",
    "phone": "Your Phone Number",
    "linkedin_profile": "https://linkedin.com/in/yourprofile",
    "portfolio_url": "https://yourportfolio.com",
    "location": "Your City, State"
  },
  "job_search": {
    "keywords": ["software engineer", "python developer", "data scientist"],
    "location": "San Francisco, CA",
    "remote_only": false,
    "experience_level": "entry",
    "salary_range": {
      "min": 60000,
      "max": 120000
    }
  },
  "common_answers": {
    "why_interested": "I am passionate about technology and solving complex problems...",
    "strengths": "My key strengths include problem-solving, attention to detail...",
    "why_company": "I admire this company's innovative approach...",
    "salary_expectation": "Based on my experience and market rate...",
    "availability": "I am available to start immediately..."
  },
  "application_settings": {
    "auto_apply": false,
    "daily_limit": 10,
    "delay_between_applications": 30,
    "cover_letter_template": "Dear Hiring Manager,\\n\\nI am excited to apply..."
  }
}
```

### Environment Variables (.env)

```env
INDEED_USERNAME=your_indeed_username@domain.com
INDEED_PASSWORD=your_secure_password
HEADLESS_MODE=false
```

## Usage

### Basic Usage

Run the application:
```bash
python app.py
```

### Advanced Usage

You can also import and use the agent programmatically:

```python
from app import JobApplicationAgent

# Create agent instance
agent = JobApplicationAgent('config.json')

# Run application session
success = agent.run_application_session()

# Get application statistics
stats = agent.get_application_stats()
print(f"Applied to {stats['total_applications']} jobs")
```

## Key Components

### JobApplicationAgent Class

The main class that handles:

- **Configuration Management**: Loads settings from JSON and environment variables
- **Browser Automation**: Sets up and manages Chrome WebDriver
- **Job Searching**: Searches Indeed for matching positions
- **Application Process**: Automates the application filling process
- **Progress Tracking**: Records all applications in CSV format

### Configuration Options

#### Job Search Settings
- `keywords`: List of job titles/keywords to search for
- `location`: Geographic location for job search
- `remote_only`: Filter for remote positions only
- `experience_level`: Target experience level
- `salary_range`: Minimum and maximum salary expectations

#### Application Settings
- `auto_apply`: Enable automatic application submission
- `daily_limit`: Maximum applications per session
- `delay_between_applications`: Delay between applications (seconds)
- `cover_letter_template`: Template for cover letters

## Output Files

- `applications_YYYYMMDD_HHMMSS.csv`: Record of all applications
- `job_application.log`: Detailed logs of the automation process

## Important Notes

### Legal and Ethical Considerations

- **Respect Website Terms**: Ensure compliance with Indeed's terms of service
- **Rate Limiting**: The agent includes delays to avoid overwhelming servers
- **Personal Use**: This tool is intended for personal job searching only

### Security

- Store credentials securely in environment variables, not in code
- Never commit `.env` files with real credentials to version control
- Use strong, unique passwords for job platform accounts

### Limitations

- Some applications may require manual intervention (captcha, phone verification)
- Complex application forms might need customization
- Website changes may break automation (requires updates)

## Troubleshooting

### Common Issues

1. **Chrome WebDriver Issues**
   - Ensure Chrome browser is installed
   - Try updating Chrome to the latest version
   - Check internet connection

2. **Login Problems**
   - Verify Indeed credentials in `.env` file
   - Check if account has two-factor authentication enabled

3. **No Jobs Found**
   - Adjust search keywords and location in `config.json`
   - Try broader search terms

4. **Application Failures**
   - Check logs in `job_application.log`
   - Some companies may block automated applications

### Debug Mode

Enable verbose logging by modifying the logging level in `app.py`:

```python
logging.basicConfig(level=logging.DEBUG)
```

## Contributing

To improve this project:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is for educational and personal use. Please respect the terms of service of job platforms and use responsibly.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review the log files
3. Ensure all dependencies are properly installed

---

**Disclaimer**: This tool should be used responsibly and in accordance with job platform terms of service. The developers are not responsible for any account restrictions or violations resulting from use of this software.
