import requests
from rich.console import Console
from rich.table import Table
console = Console()

def investigate_phone(phone):
    console.print(f"\n[bold cyan]Phone Investigation:[/bold cyan] [bold yellow]{phone}[/bold yellow]\n")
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
