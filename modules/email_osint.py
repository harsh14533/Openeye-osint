import re, socket, smtplib, requests
from rich.console import Console
from rich.table import Table
console = Console()

DISPOSABLE = {"mailinator.com","guerrillamail.com","tempmail.com","yopmail.com",
              "10minutemail.com","trashmail.com","fakeinbox.com","throwam.com"}
PROVIDERS = {"gmail.com":"Google Gmail","yahoo.com":"Yahoo Mail","outlook.com":"Microsoft Outlook",
             "hotmail.com":"Microsoft Hotmail","icloud.com":"Apple iCloud","protonmail.com":"ProtonMail",
             "proton.me":"ProtonMail","tutanota.com":"Tutanota","zoho.com":"Zoho Mail","aol.com":"AOL"}

def investigate_email(email):
    console.print(f"\n[bold cyan]Email Investigation:[/bold cyan] [bold yellow]{email}[/bold yellow]\n")
    if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", email):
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
    console.print(f"\n[cyan]Breach Check Links:[/cyan]")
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
