import sqlite3
import os
import json

DB_FILE = 'tracker.db'

def get_db_connection():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    c = conn.cursor()
    
    # Create Settings Table
    c.execute('''
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    ''')
    
    # Create Target Words Table
    # found_info will store a JSON array of dicts: [{'post_id': '', 'url': '', 'text': '', 'timestamp': ''}, ...]
    c.execute('''
        CREATE TABLE IF NOT EXISTS target_words (
            word TEXT PRIMARY KEY,
            is_found BOOLEAN DEFAULT 0,
            found_info TEXT DEFAULT '[]' 
        )
    ''')
    
    # Create Seen Posts Table
    c.execute('''
        CREATE TABLE IF NOT EXISTS seen_posts (
            post_id TEXT PRIMARY KEY
        )
    ''')
    
    conn.commit()
    conn.close()

# --- Settings ---
def get_setting(key, default=None):
    conn = get_db_connection()
    row = conn.execute('SELECT value FROM settings WHERE key = ?', (key,)).fetchone()
    conn.close()
    return row['value'] if row else default

def set_setting(key, value):
    conn = get_db_connection()
    conn.execute('''
        INSERT INTO settings (key, value)
        VALUES (?, ?)
        ON CONFLICT(key) DO UPDATE SET value=excluded.value
    ''', (key, str(value)))
    conn.commit()
    conn.close()

def get_all_settings():
    conn = get_db_connection()
    rows = conn.execute('SELECT key, value FROM settings').fetchall()
    conn.close()
    return {row['key']: row['value'] for row in rows}

# --- Target Words ---
def get_all_words():
    conn = get_db_connection()
    rows = conn.execute('SELECT * FROM target_words').fetchall()
    conn.close()
    words = []
    for row in rows:
        words.append({
            'word': row['word'],
            'is_found': bool(row['is_found']),
            'found_info': json.loads(row['found_info'])
        })
    return words

def get_active_word_strings():
    conn = get_db_connection()
    rows = conn.execute('SELECT word FROM target_words').fetchall()
    conn.close()
    return [row['word'].lower() for row in rows]

def add_word(word):
    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO target_words (word) VALUES (?)', (word.strip(),))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False # Word already exists
    finally:
        conn.close()

def delete_word(word_to_delete):
    conn = get_db_connection()
    # Case-insensitive delete
    conn.execute('DELETE FROM target_words WHERE lower(word) = lower(?)', (word_to_delete,))
    conn.commit()
    conn.close()

def mark_word_found(word, post_data):
    """
    Mark a word as found and append the post data to its found_info list.
    post_data should be a dict: {'id': '...', 'url': '...', 'text': '...', 'timestamp': ...}
    """
    conn = get_db_connection()
    # Find the original word (ignoring case)
    row = conn.execute('SELECT word, found_info FROM target_words WHERE lower(word) = lower(?)', (word,)).fetchone()
    if row:
        original_word = row['word']
        found_info = json.loads(row['found_info'])
        
        # Avoid exact duplicates
        if not any(info.get('id') == post_data.get('id') for info in found_info):
            found_info.append(post_data)
        
        conn.execute('''
            UPDATE target_words 
            SET is_found = 1, found_info = ?
            WHERE word = ?
        ''', (json.dumps(found_info), original_word))
        conn.commit()
    conn.close()

# --- Seen Posts ---
def get_seen_posts():
    conn = get_db_connection()
    rows = conn.execute('SELECT post_id FROM seen_posts').fetchall()
    conn.close()
    return {row['post_id'] for row in rows}

def add_seen_post(post_id):
    conn = get_db_connection()
    conn.execute('''
        INSERT INTO seen_posts (post_id)
        VALUES (?)
        ON CONFLICT(post_id) DO NOTHING
    ''', (str(post_id),))
    conn.commit()
    conn.close()

# Initialize DB on import
init_db()
