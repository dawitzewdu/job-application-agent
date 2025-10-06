#!/usr/bin/env python3
"""
Demonstration of the updated config.json structure
Shows how to access and use the new nested configuration
"""

import json

def main():
    """Demonstrate the new config.json structure"""
    print("🔧 Updated Configuration Structure Demo")
    print("=======================================")

    # Load the updated config
    with open('config.json', 'r') as f:
        config = json.load(f)

    print("\n📋 Configuration Structure Overview:")
    print(f"• PERSONAL_DATA: {len(config['PERSONAL_DATA'])} fields")
    print(f"• COMMON_ANSWERS: {len(config['COMMON_ANSWERS'])} screening questions")
    print(f"• JOB_FILTERS: {len(config['JOB_FILTERS'])} job search parameters")
    print(f"• APPLICATION_SETTINGS: {len(config['APPLICATION_SETTINGS'])} settings")
    print(f"• PLATFORM_SETTINGS: {len(config['PLATFORM_SETTINGS'])} platforms")

    print("\n👤 PERSONAL_DATA Section:")
    for key, value in config['PERSONAL_DATA'].items():
        print(f"  • {key}: {value}")

    print("\n❓ COMMON_ANSWERS Section (first 5):")
    answers_items = list(config['COMMON_ANSWERS'].items())[:5]
    for key, value in answers_items:
        print(f"  • {key}: {value[:50]}...")

    print(f"\n  ... and {len(config['COMMON_ANSWERS']) - 5} more answers")

    print("\n🎯 JOB_FILTERS Section:")
    for key, value in config['JOB_FILTERS'].items():
        if isinstance(value, list):
            print(f"  • {key}: {value}")
        elif isinstance(value, dict):
            print(f"  • {key}: {value}")
        else:
            print(f"  • {key}: {value}")

    print("\n⚙️ APPLICATION_SETTINGS:")
    for key, value in config['APPLICATION_SETTINGS'].items():
        print(f"  • {key}: {value}")

    print("\n🌐 PLATFORM_SETTINGS:")
    for platform, settings in config['PLATFORM_SETTINGS'].items():
        print(f"  • {platform}:")
        for key, value in settings.items():
            print(f"    - {key}: {value}")

    print("\n💡 Usage Examples:")
    print("# Access personal data:")
    print("config['PERSONAL_DATA']['full_name']")
    print("config['PERSONAL_DATA']['master_resume_pdf']")

    print("\n# Access common answers:")
    print("config['COMMON_ANSWERS']['years_experience_python']")
    print("config['COMMON_ANSWERS']['us_work_authorization']")

    print("\n# Access job filters:")
    print("config['JOB_FILTERS']['keywords']")
    print("config['JOB_FILTERS']['negative_keywords']")

    print("\n# Access application settings:")
    print("config['APPLICATION_SETTINGS']['daily_limit']")
    print("config['APPLICATION_SETTINGS']['auto_apply']")

if __name__ == "__main__":
    main()
