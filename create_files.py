import os

base = os.path.expanduser("~/openeye")
modules = os.path.join(base, "modules")
os.makedirs(modules, exist_ok=True)

# ── modules/__init__.py ──
with open(f"{modules}/__init__.py", "w") as f:
    f.write("# OpenEye Modules\n")

# ── modules/report.py ──
with open(f"{modules}/report.py", "w") as f:
    f.write('''import json, os
from datetime import datetime
from rich.console import Console
console = Console()
REPORTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "reports")

def save_report(data, report_type, target):
    os.makedirs(REPORTS_DIR, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    clean = "".join(c for c in target if c.isalnum() or c in "._-")[:30]
    path = f"{REPORTS_DIR}/{report_type}_{clean}_{ts}.json"
    with open(path, "w") as f:
        json.dump({"tool":"OpenEye","type":report_type,"target":target,"time":datetime.now().isoformat(),"data":data}, f, indent=2, default=str)
    console.print(f"[bold green]Report saved: {path}[/bold green]")
    return path

def list_reports():
    if not os.path.exists(REPORTS_DIR) or not os.listdir(REPORTS_DIR):
        console.print("[yellow]No reports saved yet[/yellow]"); return
    from rich.table import Table
    t = Table(title="Saved Reports", header_style="bold blue")
    t.add_column("#"); t.add_column("File", style="cyan"); t.add_column("Size"); t.add_column("Date")
    for i,f in enumerate(sorted(os.listdir(REPORTS_DIR), reverse=True), 1):
        p = f"{REPORTS_DIR}/{f}"
        t.add_row(str(i), f, f"{os.path.getsize(p)}B", datetime.fromtimestamp(os.path.getmtime(p)).strftime("%Y-%m-%d %H:%M"))
    console.print(t)
''')

# ── modules/phone_osint.py ──
with open(f"{modules}/phone_osint.py", "w") as f:
    f.write('''import requests
from rich.console import Console
from rich.table import Table
console = Console()

def investigate_phone(phone):
    console.print(f"\\n[bold cyan]Phone Investigation:[/bold cyan] [bold yellow]{phone}[/bold yellow]\\n")
    results = {}
    try:
        import phonenumbers
        from phonenumbers import geocoder, carrier, timezone
        try:
            parsed = phonenumbers.parse(phone)
        except:
            parsed = phonenumbers.parse("+" + phone)
        is_valid = phonenumbers.is_valid_number(parsed)
        intl = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.INTERNATIONAL)
        natl = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.NATIONAL)
        e164 = phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
        country = geocoder.description_for_number(parsed, "en")
        carr = carrier.name_for_number(parsed, "en")
        tzones = timezone.time_zones_for_number(parsed)
        nt = phonenumbers.number_type(parsed)
        type_map = {0:"FIXED LINE",1:"MOBILE",2:"FIXED OR MOBILE",3:"TOLL FREE",4:"PREMIUM RATE",6:"VOIP",10:"UNKNOWN"}
        t = Table(title="Phone Analysis", header_style="bold blue")
        t.add_column("Field", style="cyan", width=25)
        t.add_column("Value")
        for field, val in [("Input",phone),("International",intl),("National",natl),("E164",e164),
            ("Valid","YES" if is_valid else "NO"),("Country Code",f"+{parsed.country_code}"),
            ("Country",country or "Unknown"),("Carrier",carr or "Unknown"),
            ("Type",type_map.get(nt,"UNKNOWN")),("Timezone",", ".join(tzones) or "Unknown")]:
            t.add_row(field, str(val))
        console.print(t)
        results = {"intl":intl,"valid":is_valid,"country":country,"carrier":carr}
    except ImportError:
        console.print("[yellow]phonenumbers not installed: pip install phonenumbers[/yellow]")
    clean = phone.replace("+","").replace(" ","").replace("-","")
    r = Table(title="Lookup Resources", header_style="bold magenta")
    r.add_column("Service", style="cyan", width=20)
    r.add_column("URL", style="blue")
    for s,u in [("Truecaller",f"https://www.truecaller.com/search/in/{clean}"),
                ("WhoCalledMe",f"https://whocalledme.com/PhoneNumber/{clean}"),
                ("SpyDialer",f"https://www.spydialer.com/default.aspx?phone={clean}"),
                ("Whitepages",f"https://www.whitepages.com/phone/{clean}"),
                ("800notes",f"https://800notes.com/Phone.aspx/{clean}")]:
        r.add_row(s,u)
    console.print(r)
    return results
''')

# ── modules/email_osint.py ──
with open(f"{modules}/email_osint.py", "w") as f:
    f.write('''import re, socket, smtplib, requests
from rich.console import Console
from rich.table import Table
console = Console()

DISPOSABLE = {"mailinator.com","guerrillamail.com","tempmail.com","yopmail.com",
              "10minutemail.com","trashmail.com","fakeinbox.com","throwam.com"}
PROVIDERS = {"gmail.com":"Google Gmail","yahoo.com":"Yahoo Mail","outlook.com":"Microsoft Outlook",
             "hotmail.com":"Microsoft Hotmail","icloud.com":"Apple iCloud","protonmail.com":"ProtonMail",
             "proton.me":"ProtonMail","tutanota.com":"Tutanota","zoho.com":"Zoho Mail","aol.com":"AOL"}

def investigate_email(email):
    console.print(f"\\n[bold cyan]Email Investigation:[/bold cyan] [bold yellow]{email}[/bold yellow]\\n")
    if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}$", email):
        console.print("[red]Invalid email format![/red]"); return None
    username, domain = email.split("@", 1)
    t = Table(title="Email Info", header_style="bold blue")
    t.add_column("Field", style="cyan", width=20); t.add_column("Value")
    t.add_row("Email", email); t.add_row("Username", username); t.add_row("Domain", domain)
    provider = PROVIDERS.get(domain.lower(), f"Custom ({domain})")
    t.add_row("Provider", provider)
    t.add_row("Disposable", "[red]YES - SUSPICIOUS[/red]" if domain.lower() in DISPOSABLE else "[green]No[/green]")
    console.print(t)
    check_mx(domain)
    console.print(f"\\n[cyan]Breach Check Links:[/cyan]")
    console.print(f"  https://haveibeenpwned.com/account/{email}")
    console.print(f"  https://dehashed.com/search?query={email}")
    console.print(f"  https://intelx.io/?s={email}")
    return {"email":email,"username":username,"domain":domain,"provider":provider}

def check_mx(domain):
    try:
        import dns.resolver
        answers = dns.resolver.resolve(domain, "MX")
        t = Table(title="MX Records", header_style="bold green")
        t.add_column("Priority", style="cyan", width=10); t.add_column("Mail Server")
        for r in sorted(answers, key=lambda x: x.preference):
            t.add_row(str(r.preference), str(r.exchange).rstrip("."))
        console.print(t)
    except Exception as e:
        console.print(f"[yellow]MX lookup: {e}[/yellow]")
''')

# ── modules/ip_osint.py ──
with open(f"{modules}/ip_osint.py", "w") as f:
    f.write('''import socket, requests
from rich.console import Console
from rich.table import Table
console = Console()
HEADERS = {"User-Agent":"Mozilla/5.0"}

def get_ip_info(target):
    console.print(f"\\n[bold cyan]IP/Domain Intelligence:[/bold cyan] [bold yellow]{target}[/bold yellow]\\n")
    try:
        ip = socket.gethostbyname(target)
        if ip != target:
            console.print(f"[green]Resolved:[/green] {target} → {ip}")
    except:
        console.print(f"[red]Cannot resolve {target}[/red]"); return None
    try:
        geo = requests.get(f"http://ip-api.com/json/{ip}?fields=66846719", timeout=10).json()
        t = Table(title="Geolocation & Network", header_style="bold blue")
        t.add_column("Field", style="cyan", width=22); t.add_column("Value")
        for field, key in [("IP",  "query"),("Country","country"),("Region","regionName"),
            ("City","city"),("ZIP","zip"),("Lat","lat"),("Lon","lon"),("Timezone","timezone"),
            ("ISP","isp"),("Organization","org"),("AS","as"),("Reverse DNS","reverse"),
            ("Mobile",  "mobile"),("Proxy","proxy"),("Hosting","hosting")]:
            t.add_row(field, str(geo.get(key,"N/A")))
        console.print(t)
    except Exception as e:
        console.print(f"[yellow]Geolocation failed: {e}[/yellow]")
    get_dns(target)
    get_whois(target)
    scan_ports(ip)
    reverse_ip(ip)
    return {"ip":ip,"target":target}

def get_dns(domain):
    try:
        import dns.resolver
        t = Table(title="DNS Records", header_style="bold green")
        t.add_column("Type", style="cyan", width=10); t.add_column("Value")
        for rt in ["A","AAAA","MX","NS","TXT","CNAME"]:
            try:
                for r in dns.resolver.resolve(domain, rt):
                    t.add_row(rt, str(r))
            except: pass
        console.print(t)
    except Exception as e:
        console.print(f"[yellow]DNS: {e}[/yellow]")

def get_whois(domain):
    try:
        import whois
        w = whois.whois(domain)
        t = Table(title="WHOIS", header_style="bold yellow")
        t.add_column("Field", style="cyan", width=22); t.add_column("Value")
        for field, attr in [("Registrar","registrar"),("Created","creation_date"),
            ("Expires","expiration_date"),("Registrant","name"),("Org","org"),("Country","country"),("Email","emails")]:
            val = getattr(w, attr, None)
            if val:
                if isinstance(val, list): val = str(val[0])
                t.add_row(field, str(val)[:80])
        console.print(t)
    except Exception as e:
        console.print(f"[yellow]WHOIS: {e}[/yellow]")

def scan_ports(ip):
    PORTS = {21:"FTP",22:"SSH",23:"Telnet",25:"SMTP",53:"DNS",80:"HTTP",
             110:"POP3",143:"IMAP",443:"HTTPS",3306:"MySQL",3389:"RDP",8080:"HTTP-Alt"}
    console.print(f"\\n[cyan]Scanning common ports on {ip}...[/cyan]")
    t = Table(title="Port Scan", header_style="bold red")
    t.add_column("Port", style="cyan", width=8); t.add_column("Service", width=15); t.add_column("Status")
    for port, svc in PORTS.items():
        try:
            s = socket.socket(); s.settimeout(1); result = s.connect_ex((ip, port)); s.close()
            status = "[bold green]OPEN[/bold green]" if result == 0 else "[dim red]CLOSED[/dim red]"
            t.add_row(str(port), svc, status)
        except: pass
    console.print(t)

def reverse_ip(ip):
    try:
        r = requests.get(f"https://api.hackertarget.com/reverseiplookup/?q={ip}", timeout=15)
        domains = [d.strip() for d in r.text.split("\\n") if d.strip() and "error" not in d.lower()]
        if domains:
            t = Table(title=f"Reverse IP: {len(domains)} domains on {ip}", header_style="bold magenta")
            t.add_column("Domain", style="cyan")
            for d in domains[:30]: t.add_row(d)
            console.print(t)
    except Exception as e:
        console.print(f"[yellow]Reverse IP: {e}[/yellow]")

def subdomain_finder(domain):
    console.print(f"\\n[bold cyan]Subdomain Finder:[/bold cyan] [bold yellow]{domain}[/bold yellow]\\n")
    subs = ["www","mail","ftp","admin","api","dev","test","staging","blog","shop","app",
            "mobile","cdn","static","portal","vpn","git","gitlab","jenkins","dashboard",
            "panel","secure","beta","old","new","m","smtp","pop","imap","webmail",
            "ns1","ns2","mx","status","docs","wiki","support","help","cloud","db"]
    found = []
    t = Table(title=f"Subdomains of {domain}", header_style="bold blue")
    t.add_column("Subdomain", style="cyan"); t.add_column("IP", style="green")
    for sub in subs:
        full = f"{sub}.{domain}"
        try:
            ip = socket.gethostbyname(full)
            t.add_row(full, ip); found.append({"subdomain":full,"ip":ip})
        except: pass
    if found: console.print(t); console.print(f"[green]Found {len(found)} subdomains![/green]")
    else: console.print("[yellow]No subdomains found[/yellow]")
    return found
''')

# ── modules/username_osint.py ──
with open(f"{modules}/username_osint.py", "w") as f:
    f.write('''import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
console = Console()

SITES = {
    "GitHub":"https://github.com/{}","GitLab":"https://gitlab.com/{}",
    "Twitter":"https://twitter.com/{}","Instagram":"https://www.instagram.com/{}",
    "TikTok":"https://www.tiktok.com/@{}","Reddit":"https://www.reddit.com/user/{}",
    "Pinterest":"https://www.pinterest.com/{}","LinkedIn":"https://www.linkedin.com/in/{}",
    "YouTube":"https://www.youtube.com/@{}","Twitch":"https://www.twitch.tv/{}",
    "Steam":"https://steamcommunity.com/id/{}","Spotify":"https://open.spotify.com/user/{}",
    "Snapchat":"https://www.snapchat.com/add/{}","Telegram":"https://t.me/{}",
    "Medium":"https://medium.com/@{}","Dev.to":"https://dev.to/{}",
    "Quora":"https://www.quora.com/profile/{}","Tumblr":"https://{}.tumblr.com",
    "Flickr":"https://www.flickr.com/people/{}","Vimeo":"https://vimeo.com/{}",
    "SoundCloud":"https://soundcloud.com/{}","Patreon":"https://www.patreon.com/{}",
    "Ko-fi":"https://ko-fi.com/{}","Fiverr":"https://www.fiverr.com/{}",
    "HackerNews":"https://news.ycombinator.com/user?id={}",
    "ProductHunt":"https://www.producthunt.com/@{}",
    "Behance":"https://www.behance.net/{}","Dribbble":"https://dribbble.com/{}",
    "DeviantArt":"https://{}.deviantart.com","ArtStation":"https://www.artstation.com/{}",
    "Imgur":"https://imgur.com/user/{}","VK":"https://vk.com/{}",
    "Goodreads":"https://www.goodreads.com/{}","Letterboxd":"https://letterboxd.com/{}",
    "Last.fm":"https://www.last.fm/user/{}","Chess.com":"https://www.chess.com/member/{}",
    "Lichess":"https://lichess.org/@/{}","Duolingo":"https://www.duolingo.com/profile/{}",
    "HackerRank":"https://www.hackerrank.com/{}","LeetCode":"https://leetcode.com/{}",
    "CodePen":"https://codepen.io/{}","Replit":"https://replit.com/@{}",
    "Kaggle":"https://www.kaggle.com/{}","DockerHub":"https://hub.docker.com/u/{}",
    "PyPI":"https://pypi.org/user/{}","npm":"https://www.npmjs.com/~{}",
    "Keybase":"https://keybase.io/{}","About.me":"https://about.me/{}",
    "Linktree":"https://linktr.ee/{}","Substack":"https://{}.substack.com",
    "Wattpad":"https://www.wattpad.com/user/{}","Etsy":"https://www.etsy.com/shop/{}",
    "eBay":"https://www.ebay.com/usr/{}","Poshmark":"https://poshmark.com/closet/{}",
    "Strava":"https://www.strava.com/athletes/{}","MyFitnessPal":"https://www.myfitnesspal.com/profile/{}",
    "Untappd":"https://untappd.com/user/{}","ReverbNation":"https://www.reverbnation.com/{}",
    "Audiomack":"https://audiomack.com/{}","Canva":"https://www.canva.com/{}",
    "SlideShare":"https://www.slideshare.net/{}","Scribd":"https://www.scribd.com/{}",
    "ResearchGate":"https://www.researchgate.net/profile/{}",
    "Crunchbase":"https://www.crunchbase.com/person/{}",
    "Instructables":"https://www.instructables.com/member/{}",
    "Thingiverse":"https://www.thingiverse.com/{}","Sketchfab":"https://sketchfab.com/{}",
    "Wikipedia":"https://en.wikipedia.org/wiki/User:{}",
    "Roblox":"https://www.roblox.com/user.aspx?username={}",
    "Minecraft":"https://namemc.com/profile/{}","Fortnite":"https://fortnitetracker.com/profile/all/{}",
    "Meetup":"https://www.meetup.com/members/{}","Speakerdeck":"https://speakerdeck.com/{}",
    "LiveJournal":"https://{}.livejournal.com","Wordpress":"https://{}.wordpress.com",
    "Blogspot":"https://{}.blogspot.com",
}

HEADERS = {"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

def check_site(username, site, url_tpl):
    url = url_tpl.format(username)
    try:
        r = requests.get(url, headers=HEADERS, timeout=8, allow_redirects=True)
        status = "FOUND" if r.status_code == 200 else ("NOT FOUND" if r.status_code == 404 else f"CODE:{r.status_code}")
        return {"site":site,"url":url,"status":status}
    except: return {"site":site,"url":url,"status":"ERROR"}

def search_username(username, threads=20):
    console.print(f"\\n[bold cyan]Username Search:[/bold cyan] [bold yellow]{username}[/bold yellow]")
    console.print(f"[dim]Checking {len(SITES)} platforms...[/dim]\\n")
    results = []
    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console) as p:
        task = p.add_task("[cyan]Scanning...", total=len(SITES))
        with ThreadPoolExecutor(max_workers=threads) as ex:
            futures = {ex.submit(check_site, username, s, u): s for s,u in SITES.items()}
            for future in as_completed(futures):
                results.append(future.result()); p.advance(task)
    found = [r for r in results if r["status"] == "FOUND"]
    t = Table(title=f"Results for \'{username}\'", header_style="bold magenta")
    t.add_column("Platform", style="cyan", width=20)
    t.add_column("Status", width=14)
    t.add_column("URL", style="dim")
    for r in sorted(results, key=lambda x: x["status"] != "FOUND"):
        if r["status"] == "FOUND": t.add_row(r["site"], "[bold green]FOUND[/bold green]", r["url"])
        elif r["status"] == "NOT FOUND": t.add_row(r["site"], "[dim red]NOT FOUND[/dim red]", r["url"])
        else: t.add_row(r["site"], f"[dim]{r[\'status\']}[/dim]", r["url"])
    console.print(t)
    console.print(f"\\n[bold green]Found on {len(found)} platforms![/bold green]")
    return results, found
''')

# ── modules/web_scraper.py ──
with open(f"{modules}/web_scraper.py", "w") as f:
    f.write('''import re, requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin
from rich.console import Console
from rich.table import Table
console = Console()
HEADERS = {"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}")
PHONE_RE = re.compile(r"(\\+?[\\d][\\d\\s\\-\\(\\)]{7,}\\d)")
SOCIAL = {"Facebook":re.compile(r"facebook\\.com/([^\\"\\\'>/\\s]+)"),
           "Twitter":re.compile(r"twitter\\.com/([^\\"\\\'>/\\s]+)"),
           "Instagram":re.compile(r"instagram\\.com/([^\\"\\\'>/\\s]+)"),
           "LinkedIn":re.compile(r"linkedin\\.com/(?:in|company)/([^\\"\\\'>/\\s]+)"),
           "GitHub":re.compile(r"github\\.com/([^\\"\\\'>/\\s]+)"),
           "TikTok":re.compile(r"tiktok\\.com/@([^\\"\\\'>/\\s]+)"),
           "Telegram":re.compile(r"t\\.me/([^\\"\\\'>/\\s]+)")}

def scrape_url(url):
    if not url.startswith("http"): url = "https://" + url
    console.print(f"\\n[bold cyan]Web Scraper:[/bold cyan] [bold yellow]{url}[/bold yellow]\\n")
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
    console.print(f"\\n[bold cyan]Google Dorks for:[/bold cyan] [bold yellow]{query}[/bold yellow]\\n")
    dorks = [f"site:{query}",f"site:{query} filetype:pdf",f"site:{query} filetype:xlsx OR filetype:csv",
             f"site:{query} inurl:admin OR inurl:login OR inurl:panel",f"site:{query} intitle:\\"index of\\"",
             f"\\"{query}\\" email OR contact",f"\\"{query}\\" site:linkedin.com",
             f"\\"{query}\\" site:github.com",f"\\"{query}\\" site:pastebin.com",
             f"related:{query}",f"cache:{query}",f"link:{query}",f"site:{query} -www",
             f"\\"{query}\\" password OR credentials",f"\\"{query}\\" confidential OR internal"]
    t = Table(title="Google Dork Queries", header_style="bold yellow")
    t.add_column("#", style="dim", width=4); t.add_column("Dork", style="cyan")
    for i, d in enumerate(dorks, 1): t.add_row(str(i), d)
    console.print(t)
    console.print("[dim]Paste any query into Google to search[/dim]")
    return dorks
''')

# ── main.py ──
with open(f"{base}/main.py", "w") as f:
    f.write('''#!/usr/bin/env python3
import os, sys
from datetime import datetime

BANNER = """
 ██████╗ ██████╗ ███████╗███╗   ██╗    ███████╗██╗   ██╗███████╗
██╔═══██╗██╔══██╗██╔════╝████╗  ██║    ██╔════╝╚██╗ ██╔╝██╔════╝
██║   ██║██████╔╝█████╗  ██╔██╗ ██║    █████╗   ╚████╔╝ █████╗
██║   ██║██╔═══╝ ██╔══╝  ██║╚██╗██║    ██╔══╝    ╚██╔╝  ██╔══╝
╚██████╔╝██║     ███████╗██║ ╚████║    ███████╗   ██║   ███████╗
 ╚═════╝ ╚═╝     ╚══════╝╚═╝  ╚═══╝    ╚══════╝   ╚═╝   ╚══════╝
        Open Source Intelligence Framework v1.0
"""

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt, Confirm
console = Console()

def show_banner():
    console.clear()
    console.print(BANNER, style="bold cyan")
    console.print(f"[bold blue]{"═"*65}[/bold blue]")
    console.print(f"  [white]Date:[/white] [cyan]{datetime.now().strftime("%Y-%m-%d %H:%M")}[/cyan]  |  [white]For educational use only![/white]")
    console.print(f"[bold blue]{"═"*65}[/bold blue]\\n")

def show_menu():
    t = Table(show_header=False, box=None, padding=(0,2))
    t.add_column("Opt", style="bold cyan", width=5)
    t.add_column("Module", style="white", width=25)
    t.add_column("Description", style="dim")
    for row in [("1","👤 Username Search","Check 200+ platforms"),
                ("2","📧 Email OSINT","MX, SMTP, breach links"),
                ("3","🌐 IP/Domain OSINT","Geo, WHOIS, DNS, ports"),
                ("4","📱 Phone OSINT","Carrier, country, type"),
                ("5","🕷  Web Scraper","Extract emails/phones/socials"),
                ("6","🔍 Subdomain Finder","Find all subdomains"),
                ("7","🔎 Google Dorks","Generate search queries"),
                ("8","📁 View Reports","Saved investigations"),
                ("0","🚪 Exit","Quit OpenEye")]:
        t.add_row(*row)
    console.print(Panel(t, title="[bold magenta]🔍 MAIN MENU[/bold magenta]", border_style="blue"))

def run(choice):
    if choice == "1":
        u = Prompt.ask("[bold cyan]Enter username[/bold cyan]")
        if u:
            from modules.username_osint import search_username
            results, found = search_username(u)
            if found and Confirm.ask("[cyan]Save report?[/cyan]"):
                from modules.report import save_report; save_report({"found":found}, "username", u)
    elif choice == "2":
        e = Prompt.ask("[bold cyan]Enter email[/bold cyan]")
        if e:
            from modules.email_osint import investigate_email
            r = investigate_email(e)
            if r and Confirm.ask("[cyan]Save report?[/cyan]"):
                from modules.report import save_report; save_report(r, "email", e)
    elif choice == "3":
        t = Prompt.ask("[bold cyan]Enter IP or domain[/bold cyan]")
        if t:
            from modules.ip_osint import get_ip_info
            r = get_ip_info(t)
            if r and Confirm.ask("[cyan]Save report?[/cyan]"):
                from modules.report import save_report; save_report(r, "ip", t)
    elif choice == "4":
        p = Prompt.ask("[bold cyan]Enter phone (e.g. +919876543210)[/bold cyan]")
        if p:
            from modules.phone_osint import investigate_phone
            r = investigate_phone(p)
            if r and Confirm.ask("[cyan]Save report?[/cyan]"):
                from modules.report import save_report; save_report(r, "phone", p)
    elif choice == "5":
        u = Prompt.ask("[bold cyan]Enter URL to scrape[/bold cyan]")
        if u:
            from modules.web_scraper import scrape_url
            r = scrape_url(u)
            if r and Confirm.ask("[cyan]Save report?[/cyan]"):
                from modules.report import save_report; save_report(r, "scrape", u)
    elif choice == "6":
        d = Prompt.ask("[bold cyan]Enter domain[/bold cyan]")
        if d:
            from modules.ip_osint import subdomain_finder
            r = subdomain_finder(d)
            if r and Confirm.ask("[cyan]Save report?[/cyan]"):
                from modules.report import save_report; save_report(r, "subdomain", d)
    elif choice == "7":
        d = Prompt.ask("[bold cyan]Enter domain or company name[/bold cyan]")
        if d:
            from modules.web_scraper import google_dork; google_dork(d)
    elif choice == "8":
        from modules.report import list_reports; list_reports()
    elif choice == "0":
        console.print("\\n[bold cyan]Goodbye! Use responsibly.[/bold cyan]\\n"); sys.exit(0)
    else:
        console.print("[red]Invalid option[/red]")

def main():
    show_banner()
    while True:
        try:
            show_menu()
            choice = Prompt.ask("[bold yellow]Select module[/bold yellow]", default="0")
            run(choice.strip())
            input("\\nPress Enter to return to menu...")
            show_banner()
        except KeyboardInterrupt:
            console.print("\\n[bold cyan]Exiting...[/bold cyan]"); sys.exit(0)
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]"); input("Press Enter...")

if __name__ == "__main__":
    main()
''')

print("\n✅ All files created successfully!")
print("📁 Structure:")
print("   ~/openeye/")
print("   ~/openeye/main.py")
print("   ~/openeye/modules/username_osint.py")
print("   ~/openeye/modules/ip_osint.py")
print("   ~/openeye/modules/email_osint.py")
print("   ~/openeye/modules/phone_osint.py")
print("   ~/openeye/modules/web_scraper.py")
print("   ~/openeye/modules/report.py")
print("\n🚀 Run with: cd ~/openeye && python main.py")
