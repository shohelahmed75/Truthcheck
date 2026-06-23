# Truth Social Tracker 🚨

A Python & Flask-based monitoring tool that tracks posts from Donald Trump's Truth Social profile (`@realDonaldTrump`) in real-time, scans them for specific target keywords, sends instant email notifications upon detection, and offers a clean web-based dashboard for configuration.

---

## 🌟 Key Features

- **Automated Scraping**: Uses `seleniumbase` with Undetected Chromedriver (`uc=True`) to seamlessly load Truth Social and bypass Cloudflare protection.
- **Keyword Alerting**: Matches posts against active target keywords case-insensitively and sends email notifications.
- **Interactive Web Dashboard**: A modern, glassmorphic UI built with Flask, vanilla CSS, and Inter typography to:
  - **Dashboard**: Monitor active keywords, see match counts, and read recent matching posts.
  - **Target Words**: Instantly add or delete tracking keywords.
  - **Settings**: Adjust SMTP configuration (host, port, sender/recipient email, and app password) directly through the browser.
  - **Manual Trigger**: Instantly initiate a check with the **Check Now** button.
- **Persistent Storage**: Utilizes a local SQLite database (`tracker.db`) to keep track of configured settings, target words, and post histories.
- **Dual Modes**: 
  - **Web Mode**: Run Flask with a background schedule (`app.py`).
  - **CLI Mode**: Run a lightweight background terminal script powered by environment variables (`main.py`).

---

## 📁 Project Structure

```bash
├── app.py              # Flask Web Server & APScheduler background loop
├── main.py             # Alternative CLI-only background daemon
├── scraper.py          # SeleniumBase & BeautifulSoup scrapper for Truth Social
├── database.py         # SQLite connection manager and database schemas
├── tracker.py          # Logic for filtering new posts and finding keywords
├── notifier.py         # SMTP email dispatcher
├── config.py           # Configuration loader from .env
├── requirements.txt    # Python package dependencies
├── test_app.py         # Pytest test cases
├── static/
│   ├── app.js          # AJAX calls, dynamic page swapping, and toast alerts
│   └── style.css       # Premium, dark-mode, glassmorphic CSS styling
└── templates/
    └── index.html      # Main dashboard HTML template
```

---

## 🛠️ Setup & Installation

### 1. Prerequisites
- **Python 3.8+** installed.
- **Google Chrome** installed (SeleniumBase uses Chrome to run undetected).

### 2. Install Dependencies
Clone/navigate to your project folder and run:
```bash
pip install -r requirements.txt
```
*Note: SeleniumBase will download the matching ChromeDriver automatically on its first run.*

### 3. Setup Configuration
Create a `.env` file in the root directory. You can copy the template from `.env.example`:
```bash
cp .env.example .env
```

Open `.env` and fill in your details:
```ini
# Email Configuration (SMTP)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SENDER_EMAIL=your_email@gmail.com
SENDER_PASSWORD=your_app_password      # e.g., Gmail App Password
RECIPIENT_EMAIL=alert_me@gmail.com

# Target words/phrases to track (comma-separated, used in CLI mode)
TARGET_WORDS=fake news,economy,border,witch hunt
```

---

## 🚀 How to Run

You can run the application in two different ways depending on your needs:

### Option A: The Web Dashboard (Recommended)
This starts the Flask web server and triggers automated background checks every 10 minutes.
```bash
python app.py
```
Open [http://127.0.0.1:5001](http://127.0.0.1:5001) in your browser. From here, you can manage keywords, test configurations, and watch matches roll in.

### Option B: The CLI Tracker (Terminal Only)
If you prefer running a simple command-line daemon in the background without launching the web server:
```bash
python main.py
```
This reads configurations purely from your `.env` file and executes checks every 10 minutes.

---

## 📧 Email Alert Setup (Gmail)
To send emails through Gmail, standard passwords are blocked. You must use an **App Password**:
1. Go to your [Google Account Settings](https://myaccount.google.com/).
2. Enable **2-Step Verification** if you haven't already.
3. Search for **App passwords** in the search bar.
4. Generate a new app password (e.g., name it `Truth Tracker`).
5. Copy the generated 16-character password and paste it into the `SENDER_PASSWORD` field in your `.env` file or Web Settings page.

---

## 🧪 Running Tests
The project includes unit tests for verifying tracking and filtering logic:
```bash
pytest test_app.py
```
