import re, requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin
from rich.console import Console
from rich.table import Table
console = Console()
HEADERS = {"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}")
PHONE_RE = re.compile(r"(\+?[\d][\d\s\-\(\)]{7,}\d)")
SOCIAL = {"Facebook":re.compile(r"facebook\.com/([^\"\'>/\s]+)"),
           "Twitter":re.compile(r"twitter\.com/([^\"\'>/\s]+)"),
           "Instagram":re.compile(r"instagram\.com/([^\"\'>/\s]+)"),
           "LinkedIn":re.compile(r"linkedin\.com/(?:in|company)/([^\"\'>/\s]+)"),
           "GitHub":re.compile(r"github\.com/([^\"\'>/\s]+)"),
           "TikTok":re.compile(r"tiktok\.com/@([^\"\'>/\s]+)"),
           "Telegram":re.compile(r"t\.me/([^\"\'>/\s]+)")}

def scrape_url(url):
    if not url.startswith("http"): url = "https://" + url
    console.print(f"\n[bold cyan]Web Scraper:[/bold cyan] [bold yellow]{url}[/bold yellow]\n")
    try:
        r = requests.get(url, headers=HEADERS, timeout=15, allow_redirects=True)
    except Exception as e:
        console.print(f"[red]Failed: {e}[/red]"); return None
    soup = BeautifulSoup(r.text, "html.parser")
    results = {}
    # Metadata
    t = Table(title="Page Info", header_style="bold blue")
    t.add_column("Field", style="cyan", width=20); t.add_column("Value")
    title = soup.find("title")
    desc = soup.find("meta", attrs={"name":"description"})
    author = soup.find("meta", attrs={"name":"author"})
    server = r.headers.get("Server","N/A")
    powered = r.headers.get("X-Powered-By","N/A")
    for f,v in [("URL",url),("Status",str(r.status_code)),("Title",title.text.strip() if title else "N/A"),
                ("Description",(desc.get("content","N/A")[:100] if desc else "N/A")),
                ("Author",(author.get("content","N/A") if author else "N/A")),
                ("Server",server),("X-Powered-By",powered)]:
        t.add_row(f, v)
    console.print(t)
    # Emails
    emails = list(set(EMAIL_RE.findall(r.text)))
    emails = [e for e in emails if not any(s in e for s in [".png",".jpg",".gif","example.com"])]
    if emails:
        et = Table(title=f"Emails ({len(emails)})", header_style="bold green")
        et.add_column("Email", style="cyan")
        for e in emails[:30]: et.add_row(e)
        console.print(et)
    results["emails"] = emails
    # Phones
    phones = list(set(PHONE_RE.findall(r.text)))
    if phones:
        pt = Table(title=f"Phones ({len(phones)})", header_style="bold green")
        pt.add_column("Phone", style="cyan")
        for p in phones[:20]: pt.add_row(p.strip())
        console.print(pt)
    results["phones"] = phones
    # Social
    found_social = {}
    for platform, pattern in SOCIAL.items():
        matches = list(set(pattern.findall(r.text)))
        matches = [m.rstrip("/") for m in matches if m not in ["home","share","intent","sharer"]]
        if matches: found_social[platform] = matches
    if found_social:
        st = Table(title="Social Media", header_style="bold magenta")
        st.add_column("Platform", style="cyan", width=15); st.add_column("Handle")
        for p, handles in found_social.items():
            for h in handles[:3]: st.add_row(p, h)
        console.print(st)
    results["social"] = found_social
    # Technologies
    tech = []
    html_lower = r.text.lower()
    for tech_name, sigs in [("WordPress",["wp-content/","wp-includes/"]),("Joomla",["joomla"]),
        ("Drupal",["drupal"]),("Shopify",["cdn.shopify.com"]),("React",["react-dom"]),
        ("Vue.js",["vue.js","vue.min.js"]),("Angular",["ng-version"]),("jQuery",["jquery"]),
        ("Bootstrap",["bootstrap"]),("Cloudflare",["cf-ray"]),
        ("Google Analytics",["google-analytics.com","gtag("]),("Next.js",["__next"])]:
        if any(s in html_lower for s in sigs): tech.append(tech_name)
    if tech:
        tt = Table(title="Technologies Detected", header_style="bold cyan")
        tt.add_column("Technology", style="white")
        for t_item in tech: tt.add_row(t_item)
        console.print(tt)
    return results

def google_dork(query):
    console.print(f"\n[bold cyan]Google Dorks for:[/bold cyan] [bold yellow]{query}[/bold yellow]\n")
    dorks = [f"site:{query}",f"site:{query} filetype:pdf",f"site:{query} filetype:xlsx OR filetype:csv",
             f"site:{query} inurl:admin OR inurl:login OR inurl:panel",f"site:{query} intitle:\"index of\"",
             f"\"{query}\" email OR contact",f"\"{query}\" site:linkedin.com",
             f"\"{query}\" site:github.com",f"\"{query}\" site:pastebin.com",
             f"related:{query}",f"cache:{query}",f"link:{query}",f"site:{query} -www",
             f"\"{query}\" password OR credentials",f"\"{query}\" confidential OR internal"]
    t = Table(title="Google Dork Queries", header_style="bold yellow")
    t.add_column("#", style="dim", width=4); t.add_column("Dork", style="cyan")
    for i, d in enumerate(dorks, 1): t.add_row(str(i), d)
    console.print(t)
    console.print("[dim]Paste any query into Google to search[/dim]")
    return dorks
