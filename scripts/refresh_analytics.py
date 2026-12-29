"""Render Crimson Terminal cards from public GitHub data. No personal tokens required."""
import datetime as dt
import html
import json
import os
import urllib.parse
import urllib.request
from pathlib import Path

OWNER = "AadiXLab"
ROOT = Path(__file__).resolve().parents[1]
API = "https://api.github.com"
PALETTE = ["#32202b", "#6c1b36", "#a61c43", "#e11d48", "#fb7185"]
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
LANG_COLORS = ["#fb7185", "#be123c", "#fda4af", "#a78bfa", "#64748b"]
PREFERRED = ["CodeCraft", "SENTINEL-X", "ArthSaarthi-LLM-Powered-Financial-Intelligence-System-", "DSA"]
NAMES = {"ArthSaarthi-LLM-Powered-Financial-Intelligence-System-": "ArthSaarthi AI", "SENTINEL-X": "SENTINEL X"}

def request(path, data=None):
    """Use an ephemeral repository-scoped GitHub Actions token, never log it."""
    token = os.environ["GITHUB_TOKEN"]
    headers = {"Accept": "application/vnd.github+json", "Authorization": "Bearer " + token, "User-Agent": "AadiXLab-profile-analytics"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(API + path, headers=headers, data=json.dumps(data).encode() if data is not None else None)
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)

def public_repos():
    repos, page = [], 1
    while True:
        batch = request(f"/users/{OWNER}/repos?type=owner&per_page=100&page={page}")
        repos.extend(r for r in batch if not r["private"] and r["owner"]["login"].lower() == OWNER.lower())
        if len(batch) < 100:
            break
        page += 1
    return repos

def calendar():
    query = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}"""
    result = request("/graphql", {"query": query, "variables": {"login": OWNER}})
    if result.get("errors"):
        raise RuntimeError("The contribution API returned GraphQL errors; existing cards were preserved.")
    cal = result["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = sorted([day for week in cal["weeks"] for day in week["contributionDays"]], key=lambda d: d["date"])
    assert days and sum(d["contributionCount"] for d in days) == cal["totalContributions"], "Calendar totals differ"
    return days

def svg_header(height, title):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="{height}" viewBox="0 0 960 {height}" role="img"><title>{html.escape(title)}</title><rect width="960" height="{height}" rx="14" fill="#100d15"/><rect x="1" y="1" width="958" height="{height-2}" rx="14" fill="none" stroke="#592235"/><g font-family="Arial,sans-serif">'

def t(x, y, label, size=14, color="#fff1f2", extra=""):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" {extra}>{html.escape(str(label))}</text>'

def rect(x,y,w,h,fill,stroke="",rx=3):
    return f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{rx}" fill="{fill}"'+(f' stroke="{stroke}"' if stroke else "")+'/>'

def summary(days):
    total = sum(d["contributionCount"] for d in days)
    active = sum(d["contributionCount"] > 0 for d in days)
    longest = streak = 0
    previous = None
    for day in days:
        when = dt.date.fromisoformat(day["date"])
        if day["contributionCount"]:
            streak = streak + 1 if previous and (when-previous).days == 1 else 1
            longest = max(longest, streak)
            previous = when
        else:
            streak = 0
            previous = None
    return total, active, longest

def telemetry(days, repo_count):
    total, active, longest = summary(days)
    yr = dt.date.today().strftime("%d %b %Y").upper()
    svg = svg_header(374, f"Public GitHub analytics snapshot: {repo_count} repositories, {total} contributions, {active} active days, longest streak {longest} days.")
    svg += t(24,36,"DEVELOPER TELEMETRY",20,"#fb7185",'font-weight="bold"')
    svg += t(936,35,"REFRESHED · " + yr,11,"#b997a5",'text-anchor="end" font-family="monospace"')
    for i,(value,label) in enumerate([(repo_count,"PUBLIC REPOSITORIES"),(total,"YEARLY CONTRIBUTIONS"),(active,"ACTIVE DAYS"),(longest,"LONGEST STREAK (DAYS)")]):
        x = 24 + i*231
        svg += rect(x,60,219,92,"#21121e","#592235",8)
        svg += t(x+16,83,label,11,"#c9a7b5",'font-family="monospace"')
        svg += t(x+16,128,str(value).zfill(2),37,"#fb7185",'font-weight="700"')
    svg += t(24,177,"CONTRIBUTION CALENDAR",14,"#fff1f2",'font-weight="bold"')
    first = dt.date.fromisoformat(days[0]["date"])
    base = first - dt.timedelta(days=(first.weekday()+1)%7)
    last = dt.date.fromisoformat(days[-1]["date"])
    columns = 1 + (last-base).days//7
    step = min(16.7,890/columns)
    for day in days:
        d = dt.date.fromisoformat(day["date"])
        index = (d-base).days
        x, y = 37+(index//7)*step, 204+(index%7)*16.7
        svg += rect(x,y,step-3,13.7,PALETTE[LEVELS[day["contributionLevel"]]],rx=2)
        if d.day<=7 and d.weekday()==6 and index>0:
            svg += t(x,194,d.strftime("%b"),10,"#b997a5")
    svg += '<path d="M44 211 H907 V228 H44 V245 H907 V262 H44 V279 H907 V296 H44 V313 H907" fill="none" stroke="#ffe4e6" stroke-width="3.4" stroke-linecap="round" stroke-dasharray="37 6500" stroke-opacity=".9"><animate attributeName="stroke-dashoffset" values="37;-6500" dur="24s" repeatCount="indefinite"/></path>'
    svg += t(24,351,f"GitHub public calendar · {first:%d %b %Y} – {last:%d %b %Y}",12,"#b997a5")
    svg += t(781,351,"Less",11,"#b997a5")
    for i,c in enumerate(PALETTE):
        svg += rect(811+20*i,339,13,13,c,rx=2)
    svg += t(936,351,"More",11,"#b997a5",'text-anchor="end"')
    return svg + "</g></svg>"

def project_languages(repos):
    # Limit to featured project repos; exclude the profile itself and forks.
    rows = []
    for name in PREFERRED:
        found = next((r for r in repos if r["name"] == name and not r.get("fork")),None)
        if not found:
            continue
        languages = request(f"/repos/{OWNER}/{urllib.parse.quote(name,safe='')}/languages")
        if languages and sum(languages.values()) > 0:
            rows.append((NAMES.get(name,name), languages))
    if not rows:
        raise RuntimeError("No language data was available; preserving existing chart.")
    return rows

def language_card(rows):
    height = 75+58*len(rows)
    svg = svg_header(height,"GitHub Linguist code composition by featured repository")
    svg += t(24,33,"LANGUAGE COMPOSITION",19,"#fb7185",'font-weight="bold"')
    svg += t(936,33,"GITHUB LINGUIST · "+dt.date.today().strftime("%d %b %Y").upper(),11,"#b997a5",'text-anchor="end" font-family="monospace"')
    for i,(name,langs) in enumerate(rows):
        items = sorted(langs.items(),key=lambda x:-x[1])
        if len(items)>4:
            items=items[:3]+[("Other",sum(v for _,v in items[3:]))]
        total=sum(v for _,v in items)
        y=54+i*58
        svg += t(24,y+14,name,14,"#fff1f2",'font-weight="bold"')
        label=" · ".join(f"{n.upper()} {v*100/total:.1f}%" for n,v in items)
        svg += t(936,y+14,label,11,"#e7cbd4",'text-anchor="end" font-family="monospace"')
        x=24
        for j,(_,v) in enumerate(items):
            w=912*v/total
            svg += rect(x,y+24,w,10,LANG_COLORS[j],rx=2 if w>4 else 0)
            x+=w
    svg += t(24,height-9,"Code composition by repository, not developer proficiency.",10,"#b997a5")
    return svg+"</g></svg>"

def main():
    repos = public_repos()
    days = calendar()
    rows = project_languages(repos)
    # Generate and validate both SVGs before writing either; do not update partial data.
    import xml.etree.ElementTree as ET
    outputs = {"telemetry.svg": telemetry(days,len(repos)), "language-composition.svg": language_card(rows)}
    for content in outputs.values():
        ET.fromstring(content)
    for filename,content in outputs.items():
        (ROOT/"assets"/filename).write_text(content,encoding="utf-8")

if __name__ == "__main__":
    main()
