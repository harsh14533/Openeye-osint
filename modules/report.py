import json, os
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
