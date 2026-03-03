import requests
import xml.etree.ElementTree as ET
import re
from datetime import datetime
from rich.console import Console
from rich.table import Table
console = Console()

RSS_FEEDS = {
    "BBC World": "http://feeds.bbci.co.uk/news/world/rss.xml",
    "Reuters": "https://feeds.reuters.com/reuters/topNews",
    "Al Jazeera": "https://www.aljazeera.com/xml/rss/all.xml",
    "NDTV India": "https://feeds.feedburner.com/ndtvnews-top-stories",
    "Times of India": "https://timesofindia.indiatimes.com/rssfeedstopstories.cms",
    "The Hindu": "https://www.thehindu.com/news/national/feeder/default.rss",
    "Economic Times": "https://economictimes.indiatimes.com/rssfeedstopstories.cms",
    "TechCrunch": "https://techcrunch.com/feed/",
    "Wired": "https://www.wired.com/feed/rss",
    "CoinTelegraph": "https://cointelegraph.com/rss",
}

HEADERS = {"User-Agent": "Mozilla/5.0"}

def fetch_feed(name, url, max_items=5):
    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
        root = ET.fromstring(r.content)
        items = []
        for item in root.iter("item"):
            title = item.findtext("title", "").strip()
            pubdate = item.findtext("pubDate", "").strip()
            if title:
                items.append({"title": title, "date": pubdate})
            if len(items) >= max_items:
                break
        return items
    except Exception as e:
        return []

def show_news(category="all"):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    console.print("\n[bold cyan]REAL-TIME WORLD NEWS[/bold cyan]")
    console.print("[dim]Fetched live at " + now + "[/dim]\n")

    if category == "india":
        feeds = {k: v for k, v in RSS_FEEDS.items() if k in ["NDTV India", "Times of India", "The Hindu", "Economic Times"]}
    elif category == "tech":
        feeds = {k: v for k, v in RSS_FEEDS.items() if k in ["TechCrunch", "Wired", "CoinTelegraph"]}
    elif category == "business":
        feeds = {k: v for k, v in RSS_FEEDS.items() if k in ["Economic Times", "Reuters"]}
    else:
        feeds = RSS_FEEDS

    for source, url in feeds.items():
        console.print("[bold yellow]>>> " + source + "[/bold yellow]")
        items = fetch_feed(source, url)
        if not items:
            console.print("  [dim red]Could not fetch feed[/dim red]\n")
            continue
        t = Table(show_header=True, header_style="bold blue", box=None, padding=(0,1))
        t.add_column("#", style="dim", width=3)
        t.add_column("Headline", style="white", width=60)
        t.add_column("Date", style="dim", width=18)
        for i, item in enumerate(items, 1):
            date = item["date"][:16] if item["date"] else "N/A"
            t.add_row(str(i), item["title"], date)
        console.print(t)
        console.print()

def show_trending():
    console.print("\n[bold cyan]TRENDING NOW - India (Google Trends)[/bold cyan]\n")
    try:
        url = "https://trends.google.com/trends/trendingsearches/daily/rss?geo=IN"
        r = requests.get(url, headers=HEADERS, timeout=10)
        root = ET.fromstring(r.content)
        t = Table(title="Trending in India", header_style="bold red")
        t.add_column("#", style="dim", width=4)
        t.add_column("Topic", style="bold white", width=35)
        t.add_column("Traffic", style="green", width=15)
        count = 0
        for item in root.iter("item"):
            title = item.findtext("title", "").strip()
            traffic = ""
            for child in item:
                if "approx_traffic" in child.tag:
                    traffic = child.text or ""
            if title:
                count += 1
                t.add_row(str(count), title, traffic)
            if count >= 20:
                break
        console.print(t)
    except Exception as e:
        console.print("[yellow]Could not fetch trends: " + str(e) + "[/yellow]")
