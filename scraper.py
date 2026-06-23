from seleniumbase import SB
from bs4 import BeautifulSoup
import time

TRUTH_SOCIAL_URL = "https://truthsocial.com/@realDonaldTrump"

def get_latest_posts(headless=True):
    """
    Fetches the latest posts from Donald Trump's Truth Social profile.
    Returns a list of dictionaries containing post details: 'id', 'text', 'url', 'timestamp'.
    """
    posts_data = []
    
    # We use undetected-chromedriver mode (uc=True) to bypass Cloudflare
    print(f"Connecting to {TRUTH_SOCIAL_URL}...")
    with SB(uc=True, headless=headless) as sb:
        try:
            sb.open(TRUTH_SOCIAL_URL)
            
            # Cloudflare might present a challenge. undetected-chromedriver handles it mostly,
            # but let's wait a bit for the page to fully load the content.
            # We wait for the feed to appear. The exact selector might change over time,
            # but usually Truth Social has a main content area.
            try:
                # Wait for any status element to appear, with a reasonable timeout
                sb.wait_for_element('div[data-testid="status"]', timeout=30)
                print("Page loaded successfully.")
            except Exception as e:
                print(f"Warning: Timed out waiting for specific element. Assuming page might be partially loaded. Error: {e}")
            
            # Scroll down a bit to ensure posts are loaded
            sb.scroll_to_bottom()
            time.sleep(2) # brief pause to let JS render
            
            # Get the page source and parse with BeautifulSoup
            html_content = sb.get_page_source()
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Find all status update elements
            status_elements = soup.find_all('div', {'data-testid': 'status'})
            print(f"Found {len(status_elements)} posts on the page.")
            
            for status in status_elements:
                try:
                    # Extract text content
                    # Truth Social usually puts the text in a child div with specific classes
                    # Let's try to extract all text within the status, or refine to specific classes if needed
                    content_div = status.find('div', class_='status__content__text') or \
                                  status.find('div', attrs={'class': lambda e: e and 'content' in e and 'text' in e})
                    
                    if not content_div:
                        # Fallback: get all text from the status if we can't find the specific structure
                        text_content = status.get_text(separator=' ', strip=True)
                    else:
                        text_content = content_div.get_text(separator=' ', strip=True)
                        
                    # Extract timestamp/link (Truth Social links the timestamp to the post)
                    link_elem = status.find('a', class_='status__relative-time') or \
                                status.find('a', attrs={'href': lambda h: h and '/@realDonaldTrump/posts/' in h})
                    
                    post_url = ""
                    post_id = ""
                    if link_elem and link_elem.has_attr('href'):
                        href = link_elem['href']
                        if not href.startswith('http'):
                            post_url = f"https://truthsocial.com{href}"
                        else:
                            post_url = href
                        
                        # Extract ID from URL (e.g., /@realDonaldTrump/posts/112023924)
                        parts = href.split('/')
                        if parts:
                            post_id = parts[-1]
                    else:
                        # If we can't find a direct link, use a hash of the content as a fallback ID
                        post_id = str(hash(text_content))
                        post_url = TRUTH_SOCIAL_URL
                    
                    if text_content and post_id:
                        posts_data.append({
                            'id': post_id,
                            'text': text_content,
                            'url': post_url,
                            'timestamp': time.time() # Approximation as we might not easily parse relative times like "1h"
                        })
                except Exception as e:
                    print(f"Error parsing a post: {e}")
                    continue
                    
        except Exception as e:
            print(f"An error occurred while scraping: {e}")
            
    return posts_data

if __name__ == "__main__":
    # Test the scraper
    print("Testing Truth Social scraper...")
    posts = get_latest_posts(headless=False) # Run headed for testing to see what's happening
    print(f"Extracted {len(posts)} posts.")
    if posts:
        print("\nLatest Post:")
        print(f"ID: {posts[0]['id']}")
        print(f"URL: {posts[0]['url']}")
        print(f"Text: {posts[0]['text'][:200]}...")
