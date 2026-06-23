import time
from flask import Flask, render_template, request, jsonify
from apscheduler.schedulers.background import BackgroundScheduler
import database
from scraper import get_latest_posts
from tracker import get_seen_posts, get_new_posts, filter_posts_by_keywords, add_seen_post
from notifier import send_email_notification

app = Flask(__name__)

# --- Background Task ---
def check_truth_social():
    print(f"\n--- [Scheduler] Checking Truth Social at {time.strftime('%Y-%m-%d %H:%M:%S')} ---")
    try:
        posts = get_latest_posts(headless=True)
        if not posts:
            print("No posts found or failed to load Truth Social.")
            return

        seen_posts = get_seen_posts()
        new_posts = get_new_posts(posts, seen_posts)
        
        if new_posts:
            print(f"Found {len(new_posts)} new posts.")
            
            # Since filter_posts updates the DB with found items, just call it
            for post in new_posts:
                # Add to seen posts in DB
                add_seen_post(post['id'])
                
                # Check for keywords and notify
                matched_keywords_in_post = []
                # We filter one post at a time to ensure email is sent correctly per match
                for keyword in database.get_active_word_strings():
                    if keyword.lower() in post['text'].lower():
                        matched_keywords_in_post.append(keyword)
                        database.mark_word_found(keyword, post)
                        
                for kw in matched_keywords_in_post:
                    print(f"*** NEW MATCH! Keyword: '{kw}' ***")
                    send_email_notification(post, kw)
        else:
            print("No new posts.")
    except Exception as e:
        print(f"Error in background task: {e}")

# Initialize scheduler
scheduler = BackgroundScheduler()
# Run every 10 minutes
scheduler.add_job(func=check_truth_social, trigger="interval", minutes=10)
scheduler.start()

# === Web Routes ===

@app.route('/')
def index():
    return render_template('index.html')

# --- Settings APIs ---
@app.route('/api/settings', methods=['GET'])
def get_settings():
    return jsonify(database.get_all_settings())

@app.route('/api/settings', methods=['POST'])
def update_settings():
    data = request.json
    for key, value in data.items():
        database.set_setting(key, value)
    return jsonify({"status": "success"})

# --- Words APIs ---
@app.route('/api/words', methods=['GET'])
def get_words():
    return jsonify(database.get_all_words())

@app.route('/api/words', methods=['POST'])
def add_word():
    data = request.json
    word = data.get('word', '').strip()
    if not word:
        return jsonify({"error": "Word cannot be empty"}), 400
        
    success = database.add_word(word)
    if success:
        return jsonify({"status": "success", "word": word})
    else:
        return jsonify({"error": "Word already exists"}), 400

@app.route('/api/words/<word>', methods=['DELETE'])
def delete_word(word):
    database.delete_word(word)
    return jsonify({"status": "success"})

@app.route('/api/trigger_check', methods=['POST'])
def trigger_check():
    """Manually trigger the scraper for testing"""
    # Run in background to not block the request
    import threading
    threading.Thread(target=check_truth_social).start()
    return jsonify({"status": "Check started in background"})

if __name__ == '__main__':
    # Flask development server
    app.run(host='127.0.0.1', port=5001, debug=False, use_reloader=False)
