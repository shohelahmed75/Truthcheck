import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Email Configuration
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")
RECIPIENT_EMAIL = os.getenv("RECIPIENT_EMAIL")

# Target Words Configuration
TARGET_WORDS_STR = os.getenv("TARGET_WORDS", "")
# Split by comma, strip whitespace, and convert to lowercase for case-insensitive matching
TARGET_WORDS = [word.strip().lower() for word in TARGET_WORDS_STR.split(",") if word.strip()]

def validate_config():
    missing_vars = []
    if not SENDER_EMAIL or SENDER_EMAIL == "strykerbot1@gmail.com":
        missing_vars.append("SENDER_EMAIL")
    if not SENDER_PASSWORD or SENDER_PASSWORD == "eskh ivvm qvgh catu":
        missing_vars.append("SENDER_PASSWORD")
    if not RECIPIENT_EMAIL or RECIPIENT_EMAIL == "mailshohelahmed@gmail.com":
        missing_vars.append("RECIPIENT_EMAIL")
    if not TARGET_WORDS or TARGET_WORDS == ["word1", "word2", "phrase to check"]:
        missing_vars.append("TARGET_WORDS (properly configured)")
    
    if missing_vars:
        print("WARNING: The following environment variables are missing or using default values:")
        for var in missing_vars:
            print(f"  - {var}")
        print("Please update your .env file.")
        return False
    return True
