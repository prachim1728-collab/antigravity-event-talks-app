import logging
import os
import re
from flask import Flask, jsonify, render_template, request
import requests
import feedparser

app = Flask(__name__)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

FEED_URL = "https://docs.cloud.google.com/feeds/bigquery-release-notes.xml"

def clean_html_content(content_html):
    """
    Cleans up HTML content and extracts sections for better rendering or selection.
    """
    if not content_html:
        return []
    
    # We want to identify individual release items if possible.
    # In Google Cloud release feeds, the content is typically HTML.
    # Each update is usually formatted inside paragraph tags, list items, or headers.
    # Let's return the raw content but also a list of parsed sub-items for selection.
    
    # We can try to parse list items <li> or paragraphs <p> to offer granular tweet selection.
    # Let's extract clean text bullets or paragraphs.
    sub_items = []
    
    # Simple regex extraction for list items or paragraphs as a fallback
    # Find all <li>...</li> or <p>...</p> tags
    items_raw = re.findall(r'<li[^>]*>(.*?)</li>', content_html, re.DOTALL)
    if not items_raw:
        items_raw = re.findall(r'<p[^>]*>(.*?)</p>', content_html, re.DOTALL)
        
    for item in items_raw:
        # Strip HTML tags from the sub-item to make it clean text
        clean_text = re.sub(r'<[^>]+>', '', item).strip()
        # Clean up whitespace and newlines
        clean_text = re.sub(r'\s+', ' ', clean_text)
        if clean_text and len(clean_text) > 10:  # Skip trivial texts
            sub_items.append(clean_text)
            
    # If we couldn't parse any granular items, just use the stripped full content as one item
    if not sub_items:
        clean_full = re.sub(r'<[^>]+>', '', content_html).strip()
        clean_full = re.sub(r'\s+', ' ', clean_full)
        if clean_full:
            sub_items.append(clean_full)
            
    return sub_items

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/release-notes')
def get_release_notes():
    try:
        logger.info(f"Fetching feed from {FEED_URL}")
        # Fetch RSS feed
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(FEED_URL, headers=headers, timeout=15)
        response.raise_for_status()
        
        # Parse RSS feed
        feed = feedparser.parse(response.content)
        
        entries = []
        for entry in feed.entries:
            # Get the content
            content = ""
            if 'content' in entry:
                content = entry.content[0].value
            elif 'summary' in entry:
                content = entry.summary
            elif 'description' in entry:
                content = entry.description
                
            published = entry.get('published', entry.get('updated', ''))
            
            # Clean and parse sub-items
            sub_items = clean_html_content(content)
            
            entries.append({
                'id': entry.get('id', entry.get('link', '')),
                'title': entry.get('title', 'BigQuery Update'),
                'published': published,
                'link': entry.get('link', ''),
                'content': content,
                'sub_items': sub_items
            })
            
        logger.info(f"Successfully retrieved {len(entries)} release notes")
        return jsonify({
            'status': 'success',
            'feed_title': feed.feed.get('title', 'BigQuery Release Notes'),
            'entries': entries
        })
        
    except Exception as e:
        logger.error(f"Error fetching feed: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

if __name__ == '__main__':
    # Running locally
    app.run(host='127.0.0.1', port=5000, debug=True)
