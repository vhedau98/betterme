"""Fetches headlines from public RSS feeds and writes news.json. Runs daily on GitHub."""
import json, sys, urllib.request, xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

FEEDS = [
    ("India", "The Indian Express", "https://indianexpress.com/section/india/feed/", 3),
    ("India", "The Hindu", "https://www.thehindu.com/news/national/feeder/default.rss", 3),
    ("World", "BBC News", "https://feeds.bbci.co.uk/news/world/rss.xml", 4),
    ("Money", "The Hindu", "https://www.thehindu.com/business/feeder/default.rss", 3),
    ("Science", "BBC News", "https://feeds.bbci.co.uk/news/science_and_environment/rss.xml", 2),
    ("Hindi", "BBC Hindi", "https://feeds.bbci.co.uk/hindi/rss.xml", 3),
]

def parse(data, limit):
    out = []
    for item in ET.fromstring(data).iter("item"):
        title = " ".join((item.findtext("title") or "").split())
        url = (item.findtext("link") or "").strip()
        if title and url.startswith("http"):
            out.append((title, url))
        if len(out) == limit:
            break
    return out

def main():
    items, seen = [], set()
    for cat, src, feed, limit in FEEDS:
        try:
            req = urllib.request.Request(feed, headers={"User-Agent": "Mozilla/5.0 (personal news page)"})
            with urllib.request.urlopen(req, timeout=30) as r:
                found = parse(r.read(), limit)
        except Exception as e:
            print(f"Skipped {src} {cat}: {e}")
            continue
        for title, url in found:
            if url not in seen:
                seen.add(url)
                items.append({"cat": cat, "src": src, "title": title, "url": url})
    if not items:
        sys.exit("No feed worked today. Keeping the old news.")
    now = datetime.now(timezone(timedelta(hours=5, minutes=30)))
    with open("news.json", "w", encoding="utf-8") as f:
        json.dump({"date": f"{now.day} {now:%B %Y, %I:%M %p}", "items": items}, f, ensure_ascii=False, indent=1)
    print(f"Saved {len(items)} headlines")

if __name__ == "__main__":
    main()
