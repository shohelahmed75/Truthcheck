import os
import pytest
from tracker import get_new_posts, filter_posts_by_keywords

def test_get_new_posts():
    all_posts = [
        {'id': '1', 'text': 'post A'},
        {'id': '2', 'text': 'post B'},
        {'id': '3', 'text': 'post C'}
    ]
    seen_posts = {'1', '3'}
    
    new_posts = get_new_posts(all_posts, seen_posts)
    
    assert len(new_posts) == 1
    assert new_posts[0]['id'] == '2'

def test_filter_posts_by_keywords_case_insensitive():
    posts = [
        {'id': '1', 'text': 'MAKE AMERICA GREAT AGAIN!'},
        {'id': '2', 'text': 'Just had a great meeting.'},
        {'id': '3', 'text': 'The fake news media is at it again.'}
    ]
    keywords = ['america', 'fake news']
    
    matched = filter_posts_by_keywords(posts, keywords)
    
    assert len(matched) == 2
    
    matched_ids = [m[0]['id'] for m in matched]
    assert '1' in matched_ids
    assert '3' in matched_ids
    assert '2' not in matched_ids
    
def test_filter_no_keywords():
    posts = [
        {'id': '1', 'text': 'post A'},
    ]
    keywords = []
    
    matched = filter_posts_by_keywords(posts, keywords)
    assert len(matched) == 1 # If no keywords, it should return all
    assert matched[0]['id'] == '1'

# To run tests locally, you would run:
# pip install pytest
# pytest test_app.py
