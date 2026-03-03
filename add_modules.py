import os

base = os.path.expanduser("~/openeye")
modules = os.path.join(base, "modules")

# ── modules/news.py ──
with open(f"{modules}/news.py", "w") as f:
    f.write('''import requests
import xml.etree.ElementTree as ET
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
console = Console()

RSS_FEEDS = {
    "BBC World News": "http://feeds.bbci.co.uk/news/world/rss.xml",
    "Reuters": "https://feeds.reuters.com/reuters/topNews",
    "Al Jazeera": "https://www.aljazeera.com/xml/rss/all.xml",
    "India - NDTV": "https://feeds.feedburner.com/ndtvnews-top-stories",
    "India - Times of India": "https://timesofindia.indiatimes.com/rssfeedstopstories.cms",
    "India - Hindu": "https://www.thehindu.com/news/national/feeder/default.rss",
    "Tech News - TechCrunch": "https://techcrunch.com/feed/",
    "Tech News - Wired": "https://www.wired.com/feed/rss",
    "Crypto News": "https://cointelegraph.com/rss",
    "Business - Economic Times": "https://economictimes.indiatimes.com/rssfeedstopstories.cms",
}

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

def fetch_feed(name, url, max_items=5):
    try:
        r = requests.get(url, headers=HEADERS, timeout=10)
        root = ET.fromstring(r.content)
        items = []
        for item in root.iter("item"):
            title = item.findtext("title", "").strip()
            link = item.findtext("link", "").strip()
            pubdate = item.findtext("pubDate", "").strip()
            desc = item.findtext("description", "").strip()
            # Clean HTML tags from description
            import re
            desc = re.sub(r"<[^>]+>", "", desc)[:120]
            if title:
                items.append({"title": title, "link": link, "date": pubdate, "desc": desc})
            if len(items) >= max_items:
                break
        return items
    except Exception as e:
        return []

def show_news(category="all"):
    console.print(f"\n[bold cyan]🌍 REAL-TIME WORLD NEWS[/bold cyan]")
    console.print(f"[dim]Fetched live at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}[/dim]\n")

    feeds_to_use = {}
    if category == "india":
        feeds_to_use = {k: v for k, v in RSS_FEEDS.items() if "India" in k}
    elif category == "tech":
        feeds_to_use = {k: v for k, v in RSS_FEEDS.items() if "Tech" in k or "Crypto" in k}
    elif category == "business":
        feeds_to_use = {k: v for k, v in RSS_FEEDS.items() if "Business" in k or "Economic" in k}
    else:
        feeds_to_use = RSS_FEEDS

    for source, url in feeds_to_use.items():
        console.print(f"[bold yellow]📰 {source}[/bold yellow]")
        items = fetch_feed(source, url)
        if not items:
            console.print(f"  [dim red]Could not fetch feed[/dim red]\n")
            continue
        t = Table(show_header=True, header_style="bold blue", box=None, padding=(0,1))
        t.add_column("#", style="dim", width=3)
        t.add_column("Headline", style="white", width=55)
        t.add_column("Date", style="dim", width=20)
        for i, item in enumerate(items, 1):
            date = item["date"][:16] if item["date"] else "N/A"
            t.add_row(str(i), item["title"], date)
        console.print(t)
        console.print()

def show_trending():
    """Show trending topics from Google Trends RSS"""
    console.print(f"\n[bold cyan]🔥 TRENDING NOW (Google Trends - India)[/bold cyan]\n")
    try:
        url = "https://trends.google.com/trends/trendingsearches/daily/rss?geo=IN"
        r = requests.get(url, headers=HEADERS, timeout=10)
        root = ET.fromstring(r.content)
        t = Table(title="🔥 Trending in India", header_style="bold red")
        t.add_column("#", style="dim", width=4)
        t.add_column("Trending Topic", style="bold white", width=35)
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
        console.print(f"[yellow]Could not fetch trends: {e}[/yellow]")
''')

# ── modules/stocks.py ──
with open(f"{modules}/stocks.py", "w") as f:
    f.write('''import requests
import json
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
console = Console()

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

# Top Indian stocks with Yahoo Finance symbols
NIFTY50_STOCKS = {
    "Reliance": "RELIANCE.NS",
    "TCS": "TCS.NS",
    "HDFC Bank": "HDFCBANK.NS",
    "Infosys": "INFY.NS",
    "ICICI Bank": "ICICIBANK.NS",
    "HUL": "HINDUNILVR.NS",
    "ITC": "ITC.NS",
    "Kotak Bank": "KOTAKBANK.NS",
    "Wipro": "WIPRO.NS",
    "Bajaj Finance": "BAJFINANCE.NS",
    "SBI": "SBIN.NS",
    "Bharti Airtel": "BHARTIARTL.NS",
    "Asian Paints": "ASIANPAINT.NS",
    "HCL Tech": "HCLTECH.NS",
    "Maruti": "MARUTI.NS",
    "Axis Bank": "AXISBANK.NS",
    "Sun Pharma": "SUNPHARMA.NS",
    "Titan": "TITAN.NS",
    "Nestle India": "NESTLEIND.NS",
    "Tata Steel": "TATASTEEL.NS",
    "Power Grid": "POWERGRID.NS",
    "NTPC": "NTPC.NS",
    "Adani Ports": "ADANIPORTS.NS",
    "Tata Motors": "TATAMOTORS.NS",
    "Tech Mahindra": "TECHM.NS",
    "JSW Steel": "JSWSTEEL.NS",
    "UltraTech": "ULTRACEMCO.NS",
    "Bajaj Auto": "BAJAJ-AUTO.NS",
    "Dr Reddys": "DRREDDY.NS",
    "Cipla": "CIPLA.NS",
}

INDICES = {
    "NIFTY 50": "^NSEI",
    "SENSEX": "^BSESN",
    "NIFTY BANK": "^NSEBANK",
    "NIFTY IT": "^CNXIT",
    "NIFTY Midcap": "^NSEMDCP50",
    "Gold (MCX)": "GC=F",
    "USD/INR": "INR=X",
    "Crude Oil": "CL=F",
}

def get_yahoo_quote(symbol):
    """Fetch stock data from Yahoo Finance (free, no API key)"""
    try:
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?interval=1d&range=1d"
        r = requests.get(url, headers=HEADERS, timeout=10)
        data = r.json()
        meta = data["chart"]["result"][0]["meta"]
        price = meta.get("regularMarketPrice", 0)
        prev_close = meta.get("chartPreviousClose", meta.get("previousClose", 0))
        change = price - prev_close
        change_pct = (change / prev_close * 100) if prev_close else 0
        high = meta.get("regularMarketDayHigh", 0)
        low = meta.get("regularMarketDayLow", 0)
        volume = meta.get("regularMarketVolume", 0)
        currency = meta.get("currency", "INR")
        return {
            "price": price,
            "change": change,
            "change_pct": change_pct,
            "high": high,
            "low": low,
            "volume": volume,
            "currency": currency,
        }
    except Exception as e:
        return None

def show_indices():
    """Show major Indian market indices"""
    console.print(f"\n[bold cyan]📊 INDIAN MARKET INDICES[/bold cyan]")
    console.print(f"[dim]Live data at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}[/dim]\n")

    t = Table(title="🇮🇳 Indian Market Indices", header_style="bold magenta", show_lines=True)
    t.add_column("Index", style="bold white", width=18)
    t.add_column("Price", style="cyan", width=14)
    t.add_column("Change", width=12)
    t.add_column("Change %", width=12)
    t.add_column("High", style="dim", width=12)
    t.add_column("Low", style="dim", width=12)

    for name, symbol in INDICES.items():
        data = get_yahoo_quote(symbol)
        if data:
            price = f"{data['price']:,.2f}"
            change = data["change"]
            pct = data["change_pct"]
            arrow = "▲" if change >= 0 else "▼"
            color = "bold green" if change >= 0 else "bold red"
            change_str = f"[{color}]{arrow} {abs(change):,.2f}[/{color}]"
            pct_str = f"[{color}]{arrow} {abs(pct):.2f}%[/{color}]"
            high = f"{data['high']:,.2f}" if data["high"] else "N/A"
            low = f"{data['low']:,.2f}" if data["low"] else "N/A"
            t.add_row(name, price, change_str, pct_str, high, low)
        else:
            t.add_row(name, "[dim]N/A[/dim]", "-", "-", "-", "-")

    console.print(t)

def show_nifty50():
    """Show all Nifty 50 stocks"""
    console.print(f"\n[bold cyan]📈 NIFTY 50 STOCKS - LIVE PRICES[/bold cyan]")
    console.print(f"[dim]Live data at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}[/dim]\n")

    t = Table(title="Nifty 50 Stocks", header_style="bold blue", show_lines=False)
    t.add_column("#", style="dim", width=4)
    t.add_column("Company", style="bold white", width=18)
    t.add_column("Price (₹)", style="cyan", width=12)
    t.add_column("Change", width=12)
    t.add_column("Change %", width=10)
    t.add_column("High", style="dim", width=10)
    t.add_column("Low", style="dim", width=10)

    gainers = []
    losers = []

    for i, (name, symbol) in enumerate(NIFTY50_STOCKS.items(), 1):
        data = get_yahoo_quote(symbol)
        if data:
            price = f"₹{data['price']:,.2f}"
            change = data["change"]
            pct = data["change_pct"]
            arrow = "▲" if change >= 0 else "▼"
            color = "bold green" if change >= 0 else "bold red"
            change_str = f"[{color}]{arrow} {abs(change):.2f}[/{color}]"
            pct_str = f"[{color}]{abs(pct):.2f}%[/{color}]"
            high = f"₹{data['high']:,.2f}"
            low = f"₹{data['low']:,.2f}"
            t.add_row(str(i), name, price, change_str, pct_str, high, low)
            if change >= 0:
                gainers.append((name, pct))
            else:
                losers.append((name, pct))
        else:
            t.add_row(str(i), name, "[dim]N/A[/dim]", "-", "-", "-", "-")

    console.print(t)

    # Top gainers and losers
    gainers.sort(key=lambda x: x[1], reverse=True)
    losers.sort(key=lambda x: x[1])

    g = Table(title="🚀 Top Gainers", header_style="bold green")
    g.add_column("Company", style="white"); g.add_column("Change %", style="bold green")
    for name, pct in gainers[:5]:
        g.add_row(name, f"▲ {pct:.2f}%")
    console.print(g)

    l = Table(title="📉 Top Losers", header_style="bold red")
    l.add_column("Company", style="white"); l.add_column("Change %", style="bold red")
    for name, pct in losers[:5]:
        l.add_row(name, f"▼ {abs(pct):.2f}%")
    console.print(l)

def search_stock(query):
    """Search any stock by name or symbol"""
    console.print(f"\n[bold cyan]🔍 Stock Search:[/bold cyan] [bold yellow]{query}[/bold yellow]\n")

    # Check if it matches our known stocks
    symbol = None
    for name, sym in NIFTY50_STOCKS.items():
        if query.lower() in name.lower() or query.upper() in sym:
            symbol = sym
            console.print(f"[green]Found: {name} ({sym})[/green]")
            break

    # If not found, try as direct symbol
    if not symbol:
        # Try adding .NS for NSE
        symbol = query.upper()
        if not symbol.endswith(".NS") and not symbol.endswith(".BO"):
            symbol = symbol + ".NS"
        console.print(f"[dim]Trying symbol: {symbol}[/dim]")

    data = get_yahoo_quote(symbol)
    if data:
        t = Table(title=f"Stock Details: {query.upper()}", header_style="bold blue", show_lines=True)
        t.add_column("Field", style="cyan", width=20)
        t.add_column("Value", style="white")
        arrow = "▲" if data["change"] >= 0 else "▼"
        color = "green" if data["change"] >= 0 else "red"
        for field, val in [
            ("Symbol", symbol),
            ("Current Price", f"₹{data['price']:,.2f}"),
            ("Change", f"[{color}]{arrow} {abs(data['change']):.2f}[/{color}]"),
            ("Change %", f"[{color}]{arrow} {abs(data['change_pct']):.2f}%[/{color}]"),
            ("Day High", f"₹{data['high']:,.2f}"),
            ("Day Low", f"₹{data['low']:,.2f}"),
            ("Volume", f"{data['volume']:,}"),
            ("Currency", data["currency"]),
        ]:
            t.add_row(field, str(val))
        console.print(t)
    else:
        console.print(f"[red]Could not find stock: {query}[/red]")
        console.print("[dim]Try with NSE symbol e.g. RELIANCE, TCS, INFY[/dim]")
    return data

def market_summary():
    """Quick market summary"""
    show_indices()
''')

# ── Update main.py to include new modules ──
main_path = f"{base}/main.py"
with open(main_path, "r") as f:
    content = f.read()

# Add new menu items
old_menu = '("0","🚪 Exit","Quit OpenEye")]:'
new_menu = '''("9","📰 World News","Real-time news headlines"),
                ("10","📊 Indian Stocks","Live NSE/BSE market data"),
                ("11","🔥 Trending","What\'s trending in India"),
                ("0","🚪 Exit","Quit OpenEye")]:'''
content = content.replace(old_menu, new_menu)

# Add new handlers
old_handler = '''elif choice == "0":
        console.print("\\n[bold cyan]Goodbye! Use responsibly.[/bold cyan]\\n"); sys.exit(0)'''
new_handler = '''elif choice == "9":
        cat = Prompt.ask("[cyan]Category[/cyan]", choices=["all","india","tech","business"], default="all")
        from modules.news import show_news; show_news(cat)
    elif choice == "10":
        opt = Prompt.ask("[cyan]Option[/cyan]", choices=["indices","nifty50","search"], default="indices")
        from modules.stocks import show_indices, show_nifty50, search_stock
        if opt == "indices": show_indices()
        elif opt == "nifty50": show_nifty50()
        elif opt == "search":
            q = Prompt.ask("[cyan]Enter stock name or symbol[/cyan]")
            if q: search_stock(q)
    elif choice == "11":
        from modules.news import show_trending; show_trending()
    elif choice == "0":
        console.print("\\n[bold cyan]Goodbye! Use responsibly.[/bold cyan]\\n"); sys.exit(0)'''
content = content.replace(old_handler, new_handler)

with open(main_path, "w") as f:
    f.write(content)

print("\n✅ New modules added successfully!")
print("\n📦 Now install 1 extra package:")
print("   pip install yfinance")
print("\n🚀 Then run: cd ~/openeye && python main.py")
print("\n🆕 New modules added:")
print("   [9]  📰 World News - Live headlines")
print("   [10] 📊 Indian Stocks - NSE/BSE live prices")
print("   [11] 🔥 Trending - What's trending in India")
