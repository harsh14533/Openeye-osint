#!/usr/bin/env python3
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
    console.print(f"[bold blue]{"═"*65}[/bold blue]\n")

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
                ("9","📰 World News","Real-time news headlines"),
                ("10","📊 Indian Stocks","Live NSE/BSE market data"),
                ("11","🔥 Trending","What's trending in India"),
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
    elif choice == "9":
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
        console.print("\n[bold cyan]Goodbye! Use responsibly.[/bold cyan]\n"); sys.exit(0)
    else:
        console.print("[red]Invalid option[/red]")

def main():
    show_banner()
    while True:
        try:
            show_menu()
            choice = Prompt.ask("[bold yellow]Select module[/bold yellow]", default="0")
            run(choice.strip())
            input("\nPress Enter to return to menu...")
            show_banner()
        except KeyboardInterrupt:
            console.print("\n[bold cyan]Exiting...[/bold cyan]"); sys.exit(0)
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]"); input("Press Enter...")

if __name__ == "__main__":
    main()
