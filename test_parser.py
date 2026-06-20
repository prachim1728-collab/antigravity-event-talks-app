import feedparser
import requests
import re

url = 'https://docs.cloud.google.com/feeds/bigquery-release-notes.xml'
feed = feedparser.parse(requests.get(url).content)
first = feed.entries[0]
content = first.content[0].value if 'content' in first else first.summary
print('--- Original Content ---')
print(content[:600])

def clean_html_content(content_html):
    sub_items = []
    # Let's find matches for list items first
    items_raw = re.findall(r'<li[^>]*>(.*?)</li>', content_html, re.DOTALL)
    if not items_raw:
        # Match paragraph items
        items_raw = re.findall(r'<p[^>]*>(.*?)</p>', content_html, re.DOTALL)
    for item in items_raw:
        clean_text = re.sub(r'<[^>]+>', "", item).strip()
        clean_text = re.sub(r'\s+', " ", clean_text)
        if clean_text and len(clean_text) > 10:
            sub_items.append(clean_text)
    if not sub_items:
        clean_full = re.sub(r'<[^>]+>', "", content_html).strip()
        clean_full = re.sub(r'\s+', " ", clean_full)
        if clean_full:
            sub_items.append(clean_full)
    return sub_items

print('--- Parsed Sub Items ---')
for idx, item in enumerate(clean_html_content(content)):
    print(f'{idx}: {item}')
