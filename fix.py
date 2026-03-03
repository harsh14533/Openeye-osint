import os

base = os.path.expanduser("~/openeye")
modules = os.path.join(base, "modules")

# Fix news.py - replace problematic f-string at line 46
news_path = f"{modules}/news.py"
with open(news_path, "r") as f:
    content = f.read()

content = content.replace(
    'f"[dim]Fetched live at {datetime.now().strftime(\'%Y-%m-%d %H:%M:%S\')}[/dim]"',
    '"[dim]Fetched live at " + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "[/dim]"'
)
content = content.replace(
    'f"[dim]Live data at {datetime.now().strftime(\'%Y-%m-%d %H:%M:%S\')}[/dim]"',
    '"[dim]Live data at " + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "[/dim]"'
)

with open(news_path, "w") as f:
    f.write(content)
print("[+] news.py fixed!")

# Fix stocks.py
stocks_path = f"{modules}/stocks.py"
with open(stocks_path, "r") as f:
    content = f.read()

content = content.replace(
    'f"[dim]Live data at {datetime.now().strftime(\'%Y-%m-%d %H:%M:%S\')}[/dim]"',
    '"[dim]Live data at " + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "[/dim]"'
)
content = content.replace(
    "f\"[dim]Live data at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}[/dim]\"",
    '"[dim]Live data at " + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "[/dim]"'
)

with open(stocks_path, "w") as f:
    f.write(content)
print("[+] stocks.py fixed!")

# Now rewrite both files cleanly
# ── Rewrite news.py ──
with open(news_path, "w") as f:
    f.write('''import requests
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
    console.print("\\n[bold cyan]REAL-TIME WORLD NEWS[/bold cyan]")
    console.print("[dim]Fetched live at " + now + "[/dim]\\n")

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
            console.print("  [dim red]Could not fetch feed[/dim red]\\n")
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
    console.print("\\n[bold cyan]TRENDING NOW - India (Google Trends)[/bold cyan]\\n")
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
''')
print("[+] news.py rewritten cleanly!")

# ── Rewrite stocks.py ──
with open(stocks_path, "w") as f:
    f.write('''import requests
from datetime import datetime
from rich.console import Console
from rich.table import Table
console = Console()

HEADERS = {"User-Agent": "Mozilla/5.0"}

NIFTY_STOCKS = {
    "Reliance": "RELIANCE.NS", "TCS": "TCS.NS",
    "HDFC Bank": "HDFCBANK.NS", "Infosys": "INFY.NS",
    "ICICI Bank": "ICICIBANK.NS", "HUL": "HINDUNILVR.NS",
    "ITC": "ITC.NS", "Kotak Bank": "KOTAKBANK.NS",
    "Wipro": "WIPRO.NS", "Bajaj Finance": "BAJFINANCE.NS",
    "SBI": "SBIN.NS", "Bharti Airtel": "BHARTIARTL.NS",
    "Asian Paints": "ASIANPAINT.NS", "HCL Tech": "HCLTECH.NS",
    "Maruti": "MARUTI.NS", "Axis Bank": "AXISBANK.NS",
    "Sun Pharma": "SUNPHARMA.NS", "Titan": "TITAN.NS",
    "Tata Steel": "TATASTEEL.NS", "Tata Motors": "TATAMOTORS.NS",
    "Tech Mahindra": "TECHM.NS", "JSW Steel": "JSWSTEEL.NS",
    "NTPC": "NTPC.NS", "Power Grid": "POWERGRID.NS",
    "Dr Reddys": "DRREDDY.NS", "Cipla": "CIPLA.NS",
    "Bajaj Auto": "BAJAJ-AUTO.NS", "UltraTech": "ULTRACEMCO.NS",
    "Adani Ports": "ADANIPORTS.NS", "Nestle India": "NESTLEIND.NS",
}

INDICES = {
    "NIFTY 50": "^NSEI",
    "SENSEX": "^BSESN",
    "NIFTY BANK": "^NSEBANK",
    "NIFTY IT": "^CNXIT",
    "USD/INR": "INR=X",
    "Gold": "GC=F",
    "Crude Oil": "CL=F",
}

def get_quote(symbol):
    try:
        url = "https://query1.finance.yahoo.com/v8/finance/chart/" + symbol + "?interval=1d&range=1d"
        r = requests.get(url, headers=HEADERS, timeout=10)
        data = r.json()
        meta = data["chart"]["result"][0]["meta"]
        price = meta.get("regularMarketPrice", 0)
        prev = meta.get("chartPreviousClose", meta.get("previousClose", price))
        change = price - prev
        pct = (change / prev * 100) if prev else 0
        return {
            "price": price,
            "change": change,
            "pct": pct,
            "high": meta.get("regularMarketDayHigh", 0),
            "low": meta.get("regularMarketDayLow", 0),
            "volume": meta.get("regularMarketVolume", 0),
        }
    except Exception:
        return None

def show_indices():
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    console.print("\\n[bold cyan]INDIAN MARKET INDICES[/bold cyan]")
    console.print("[dim]Live at " + now + "[/dim]\\n")
    t = Table(title="Indian Market Indices", header_style="bold magenta", show_lines=True)
    t.add_column("Index", style="bold white", width=16)
    t.add_column("Price", style="cyan", width=14)
    t.add_column("Change", width=14)
    t.add_column("Change %", width=12)
    t.add_column("High", style="dim", width=12)
    t.add_column("Low", style="dim", width=12)
    for name, sym in INDICES.items():
        d = get_quote(sym)
        if d:
            arrow = "UP" if d["change"] >= 0 else "DN"
            col = "bold green" if d["change"] >= 0 else "bold red"
            t.add_row(
                name,
                str(round(d["price"], 2)),
                "[" + col + "]" + arrow + " " + str(round(abs(d["change"]), 2)) + "[/" + col + "]",
                "[" + col + "]" + str(round(abs(d["pct"]), 2)) + "%[/" + col + "]",
                str(round(d["high"], 2)),
                str(round(d["low"], 2)),
            )
        else:
            t.add_row(name, "N/A", "-", "-", "-", "-")
    console.print(t)

def show_nifty50():
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    console.print("\\n[bold cyan]NIFTY 50 LIVE PRICES[/bold cyan]")
    console.print("[dim]Live at " + now + "[/dim]\\n")
    t = Table(title="Nifty 50 Stocks", header_style="bold blue")
    t.add_column("#", style="dim", width=4)
    t.add_column("Company", style="bold white", width=16)
    t.add_column("Price", style="cyan", width=10)
    t.add_column("Change", width=12)
    t.add_column("%", width=10)
    gainers = []
    losers = []
    for i, (name, sym) in enumerate(NIFTY_STOCKS.items(), 1):
        d = get_quote(sym)
        if d:
            col = "bold green" if d["change"] >= 0 else "bold red"
            arrow = "+" if d["change"] >= 0 else "-"
            t.add_row(
                str(i), name,
                str(round(d["price"], 2)),
                "[" + col + "]" + arrow + str(round(abs(d["change"]), 2)) + "[/" + col + "]",
                "[" + col + "]" + arrow + str(round(abs(d["pct"]), 2)) + "%[/" + col + "]",
            )
            if d["change"] >= 0:
                gainers.append((name, d["pct"]))
            else:
                losers.append((name, d["pct"]))
        else:
            t.add_row(str(i), name, "N/A", "-", "-")
    console.print(t)
    gainers.sort(key=lambda x: x[1], reverse=True)
    losers.sort(key=lambda x: x[1])
    g = Table(title="Top Gainers", header_style="bold green")
    g.add_column("Company"); g.add_column("Change %", style="bold green")
    for name, pct in gainers[:5]:
        g.add_row(name, "+" + str(round(pct, 2)) + "%")
    console.print(g)
    l = Table(title="Top Losers", header_style="bold red")
    l.add_column("Company"); l.add_column("Change %", style="bold red")
    for name, pct in losers[:5]:
        l.add_row(name, str(round(pct, 2)) + "%")
    console.print(l)

def search_stock(query):
    console.print("\\n[bold cyan]Stock Search: " + query + "[/bold cyan]\\n")
    symbol = None
    for name, sym in NIFTY_STOCKS.items():
        if query.lower() in name.lower() or query.upper() in sym:
            symbol = sym
            console.print("[green]Found: " + name + " (" + sym + ")[/green]")
            break
    if not symbol:
        symbol = query.upper()
        if not symbol.endswith(".NS") and not symbol.endswith(".BO"):
            symbol = symbol + ".NS"
    d = get_quote(symbol)
    if d:
        col = "green" if d["change"] >= 0 else "red"
        arrow = "+" if d["change"] >= 0 else "-"
        t = Table(title="Stock: " + symbol, header_style="bold blue", show_lines=True)
        t.add_column("Field", style="cyan", width=20)
        t.add_column("Value", style="white")
        t.add_row("Symbol", symbol)
        t.add_row("Price", "Rs " + str(round(d["price"], 2)))
        t.add_row("Change", "[" + col + "]" + arrow + str(round(abs(d["change"]), 2)) + "[/" + col + "]")
        t.add_row("Change %", "[" + col + "]" + arrow + str(round(abs(d["pct"]), 2)) + "%[/" + col + "]")
        t.add_row("Day High", "Rs " + str(round(d["high"], 2)))
        t.add_row("Day Low", "Rs " + str(round(d["low"], 2)))
        t.add_row("Volume", str(d["volume"]))
        console.print(t)
    else:
        console.print("[red]Not found: " + query + "[/red]")
        console.print("[dim]Try NSE symbol e.g. RELIANCE, TCS, INFY[/dim]")
    return d

def market_summary():
    show_indices()
''')
print("[+] stocks.py rewritten cleanly!")
print("\n✅ ALL FIXED! Run: cd ~/openeye && python main.py")
