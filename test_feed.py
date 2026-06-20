import requests
import xml.etree.ElementTree as ET

url = "https://docs.cloud.google.com/feeds/bigquery-release-notes.xml"

try:
    response = requests.get(url, timeout=10)
    print(f"Status code: {response.status_code}")
    print("First 1000 characters of response:")
    print(response.text[:1000])
    
    # Let's try parsing it with ElementTree
    root = ET.fromstring(response.content)
    print("\nRoot tag:", root.tag)
    
    # Namespaces are usually present in Atom feeds
    # Let's extract and register namespaces
    ns = {'atom': 'http://www.w3.org/2005/Atom'}
    
    entries = root.findall('atom:entry', ns)
    print(f"Number of entries: {len(entries)}")
    if entries:
        first = entries[0]
        title = first.find('atom:title', ns)
        updated = first.find('atom:updated', ns)
        content = first.find('atom:content', ns)
        print("First Entry Title:", title.text if title is not None else "N/A")
        print("First Entry Updated:", updated.text if updated is not None else "N/A")
        print("First Entry Content snippet:", content.text[:200] if content is not None and content.text else "N/A")
        
except Exception as e:
    print("Error:", e)
