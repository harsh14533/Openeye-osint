import socket, requests
from rich.console import Console
from rich.table import Table
console = Console()
HEADERS = {"User-Agent":"Mozilla/5.0"}

def get_ip_info(target):
    console.print(f"\n[bold cyan]IP/Domain Intelligence:[/bold cyan] [bold yellow]{target}[/bold yellow]\n")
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
    console.print(f"\n[cyan]Scanning common ports on {ip}...[/cyan]")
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
        domains = [d.strip() for d in r.text.split("\n") if d.strip() and "error" not in d.lower()]
        if domains:
            t = Table(title=f"Reverse IP: {len(domains)} domains on {ip}", header_style="bold magenta")
            t.add_column("Domain", style="cyan")
            for d in domains[:30]: t.add_row(d)
            console.print(t)
    except Exception as e:
        console.print(f"[yellow]Reverse IP: {e}[/yellow]")

def subdomain_finder(domain):
    console.print(f"\n[bold cyan]Subdomain Finder:[/bold cyan] [bold yellow]{domain}[/bold yellow]\n")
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
