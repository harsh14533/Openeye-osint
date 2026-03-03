import requests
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
    console.print(f"\n[bold cyan]Username Search:[/bold cyan] [bold yellow]{username}[/bold yellow]")
    console.print(f"[dim]Checking {len(SITES)} platforms...[/dim]\n")
    results = []
    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), console=console) as p:
        task = p.add_task("[cyan]Scanning...", total=len(SITES))
        with ThreadPoolExecutor(max_workers=threads) as ex:
            futures = {ex.submit(check_site, username, s, u): s for s,u in SITES.items()}
            for future in as_completed(futures):
                results.append(future.result()); p.advance(task)
    found = [r for r in results if r["status"] == "FOUND"]
    t = Table(title=f"Results for '{username}'", header_style="bold magenta")
    t.add_column("Platform", style="cyan", width=20)
    t.add_column("Status", width=14)
    t.add_column("URL", style="dim")
    for r in sorted(results, key=lambda x: x["status"] != "FOUND"):
        if r["status"] == "FOUND": t.add_row(r["site"], "[bold green]FOUND[/bold green]", r["url"])
        elif r["status"] == "NOT FOUND": t.add_row(r["site"], "[dim red]NOT FOUND[/dim red]", r["url"])
        else: t.add_row(r["site"], f"[dim]{r['status']}[/dim]", r["url"])
    console.print(t)
    console.print(f"\n[bold green]Found on {len(found)} platforms![/bold green]")
    return results, found
