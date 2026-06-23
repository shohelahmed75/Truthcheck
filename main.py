import time
import sys
from config import validate_config, TARGET_WORDS, RECIPIENT_EMAIL
from scraper import get_latest_posts
from tracker import load_seen_posts, save_seen_posts
from notifier import send_email_notification

# Time to wait between checks (in seconds)
# Truth Social might block if we check too aggressively. 10-15 minutes is a good starting point.
CHECK_INTERVAL_SECONDS = 600 

def main():
    print("=======================================")
    print("Truth Social Tracker Started")
    print(f"Tracking words: {TARGET_WORDS}")
    print(f"Alerts will be sent to: {RECIPIENT_EMAIL}")
    print("=======================================\n")
    
    seen_posts = load_seen_posts()
    print(f"Loaded {len(seen_posts)} previously seen posts from database.")
    
    # We load previously seen posts, but if it's the very first time running,
    # we don't want to alert on the last 20 posts immediately.
    # We will just mark them as seen on the first run.
    first_run = (len(seen_posts) == 0)
    if first_run:
        print("First run detected. Initializing database without sending alerts...")
        
    while True:
        print(f"\n--- Checking for new posts at {time.strftime('%Y-%m-%d %H:%M:%S')} ---")
        try:
            # 1. Scrape latest posts
            # We run in headless mode for the background loop to avoid popping up browsers
            posts = get_latest_posts(headless=True)
            
            if not posts:
                print("No posts found or failed to load Truth Social.")
            else:
                # 2. Check which ones are new
                new_posts = []
                for p in posts:
                    if p['id'] not in seen_posts:
                        new_posts.append(p)
                        seen_posts.add(p['id']) # Mark as seen
                        
                if new_posts:
                    print(f"Found {len(new_posts)} new posts.")
                    
                    if first_run:
                        print("Skipping alerts for the first run.")
                    else:
                        # 3. Check for keywords
                        for post in new_posts:
                            post_text_lower = post['text'].lower()
                            matched_keyword = None
                            
                            for keyword in TARGET_WORDS:
                                if keyword in post_text_lower:
                                    matched_keyword = keyword
                                    break
                                    
                            if matched_keyword:
                                print(f"*** NEW MATCH! Keyword: '{matched_keyword}' ***")
                                # 4. Send Email
                                send_email_notification(RECIPIENT_EMAIL, post, matched_keyword)
                            else:
                                print(f"Post {post['id']} did not match any keywords.")
                else:
                    print("No new posts.")
                
                # 5. Save the updated database
                save_seen_posts(seen_posts)
                
            first_run = False # First run is over
            
        except Exception as e:
            print(f"An error occurred in the main loop: {e}")
            
        # 6. Wait for the next check
        print(f"Waiting for {CHECK_INTERVAL_SECONDS // 60} minutes before the next check...")
        time.sleep(CHECK_INTERVAL_SECONDS)

if __name__ == "__main__":
    # Validate the configuration before starting the main loop
    if validate_config():
        try:
            main()
        except KeyboardInterrupt:
            print("\nTracker stopped by user.")
            sys.exit(0)
    else:
        print("Please resolve configuration issues before running the tracker.")
        sys.exit(1)
