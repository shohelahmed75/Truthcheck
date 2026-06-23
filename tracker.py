from database import get_seen_posts, add_seen_post, get_active_word_strings, mark_word_found

def load_seen_posts():
    """Load the set of already processed post IDs from the database."""
    return get_seen_posts()

def save_seen_posts(seen_posts):
    """
    Save the set of processed post IDs to the database.
    Now we can just add them iteratively since SQLite handles conflicts.
    This function is maintained for compatibility but we might directly 
    call add_seen_post per item instead in main.py.
    """
    for post_id in seen_posts:
        add_seen_post(post_id)

def get_new_posts(all_posts, seen_posts):
    """Filter out posts that have already been seen."""
    new_posts = []
    for post in all_posts:
        if post['id'] not in seen_posts:
            new_posts.append(post)
    return new_posts

def filter_posts_by_keywords(posts, keywords=None):
    """
    Filter the posts to only include those that contain at least one of the keywords.
    Matching is done case-insensitively.
    If keywords is not provided, it fetches the active ones from the DB.
    """
    if keywords is None:
        keywords = get_active_word_strings()
        
    if not keywords:
        return [] # No words to check, don't alert on everything
        
    matched_posts = []
    for post in posts:
        text_lower = post['text'].lower()
        for keyword in keywords:
            if keyword.lower() in text_lower:
                matched_posts.append((post, keyword))
                # Also mark it in the database that we found it
                mark_word_found(keyword, post)
                break # Only need one match to include the post contextually
    return matched_posts
