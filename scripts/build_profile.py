"""Regenerates the animated profile assets and the merged-PR list in README.md.

Runs daily from .github/workflows/profile.yml, and works locally too (no token needed,
GITHUB_TOKEN just raises the API rate limit). Standard library only.
"""
import html
import json
import os
import re
import urllib.request
from pathlib import Path

USER = "SoftSage07"
ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

# Repos shown as cards (same as the pinned ones on the profile), with a one-line pitch each.
FEATURED = {
    "Stated-vs-Actual-Compliance-": "Measures the gap between what an LLM agent says it will do and what its tool calls actually do.",
    "does-reasoning-help": "Controlled study of chain-of-thought on financial sentiment: +27.7 pp accuracy over zero-shot.",
    "EquiSense": "Real-time market signal from multi-source news with FinBERT and a reliability index.",
    "alignment_faking_dataset": "Do models refuse differently when an oversight signal is injected mid-conversation? A 4-condition pilot.",
    "Rejection_feedback": "TARA project: does telling an agent its output was rejected help it slip past a safety monitor?",
}

BG, CARD, LINE, ACCENT, ACCENT2, TEXT, MUTED = (
    "#07211F", "#0B2B28", "#134E4A", "#2DD4BF", "#0D9488", "#F0FFF0", "#94A3A3")
LANG_COLORS = {"Python": "#3572A5", "Jupyter Notebook": "#DA5B0B", "HTML": "#e34c26",
               "JavaScript": "#f1e05a", "CSS": "#563d7c", "TypeScript": "#3178c6"}
FONT = "font-family:'Segoe UI',Ubuntu,'Helvetica Neue',sans-serif"


def get(url, raw=False):
    req = urllib.request.Request(url, headers={"User-Agent": "profile-builder",
                                               "Accept": "application/vnd.github+json"})
    token = os.environ.get("GITHUB_TOKEN")
    if token and "api.github.com" in url:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as r:
        body = r.read().decode()
    return body if raw else json.loads(body)


def esc(s):
    return html.escape(s or "", quote=True)


def wrap(text, width):
    lines, cur = [], ""
    for word in text.split():
        if len(cur) + len(word) + 1 > width and cur:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}".strip()
    return lines + [cur] if cur else lines


def stats_svg(stats):
    w, h = 840, 150
    items = list(stats.items())
    cell = w / len(items)
    parts = []
    for i, (label, value) in enumerate(items):
        x = cell * i + cell / 2
        d = 0.25 + i * 0.18
        parts.append(f"""
  <g class="stat" style="animation-delay:{d:.2f}s">
    <text x="{x:.0f}" y="72" class="num">{esc(str(value))}</text>
    <text x="{x:.0f}" y="100" class="lbl">{esc(label)}</text>
    <rect x="{x - 22:.0f}" y="114" width="44" height="3" rx="1.5" class="bar" style="animation-delay:{d + 0.3:.2f}s"/>
  </g>""")
        if i:
            parts.append(f'  <line x1="{cell * i:.0f}" y1="40" x2="{cell * i:.0f}" y2="112" stroke="{LINE}"/>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <style>
    .num {{ {FONT}; font-size:34px; font-weight:700; fill:{TEXT}; text-anchor:middle; }}
    .lbl {{ {FONT}; font-size:13px; fill:{MUTED}; text-anchor:middle; letter-spacing:.06em; text-transform:uppercase; }}
    .stat {{ opacity:0; animation: up .7s ease-out forwards; }}
    .bar {{ fill:{ACCENT}; transform-box:fill-box; transform-origin:center; transform:scaleX(0); animation: grow .6s ease-out forwards; }}
    .glow {{ animation: pulse 4s ease-in-out infinite; }}
    @keyframes up {{ from {{ opacity:0; transform:translateY(12px); }} to {{ opacity:1; transform:none; }} }}
    @keyframes grow {{ to {{ transform:scaleX(1); }} }}
    @keyframes pulse {{ 0%,100% {{ stroke-opacity:.35; }} 50% {{ stroke-opacity:1; }} }}
  </style>
  <defs><linearGradient id="g" x1="0" x2="1"><stop offset="0" stop-color="{ACCENT2}"/><stop offset="1" stop-color="{ACCENT}"/></linearGradient></defs>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="{BG}" stroke="url(#g)" stroke-width="1.5" class="glow"/>
{''.join(parts)}
</svg>
"""


def card_svg(repo, pitch, index):
    w, h = 410, 150
    lang = repo.get("language") or "Research"
    color = LANG_COLORS.get(lang, ACCENT)
    name = repo["name"].rstrip("-").replace("_", " ").replace("-", " ")
    lines = wrap(pitch, 54)[:3]
    desc = "".join(f'<tspan x="22" dy="{0 if i == 0 else 19}">{esc(l)}</tspan>' for i, l in enumerate(lines))
    delay = index * 0.15
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <style>
    .card {{ opacity:0; animation: in .7s ease-out {delay:.2f}s forwards; }}
    .title {{ {FONT}; font-size:17px; font-weight:700; fill:{ACCENT}; }}
    .desc {{ {FONT}; font-size:13px; fill:{TEXT}; }}
    .meta {{ {FONT}; font-size:12px; fill:{MUTED}; }}
    .shine {{ animation: sweep 5s ease-in-out {delay + 1:.2f}s infinite; }}
    @keyframes in {{ from {{ opacity:0; transform:translateY(10px); }} to {{ opacity:1; transform:none; }} }}
    @keyframes sweep {{ 0% {{ transform:translateX(-160px); }} 35%,100% {{ transform:translateX({w + 160}px); }} }}
  </style>
  <defs>
    <linearGradient id="s" x1="0" x2="1"><stop offset="0" stop-color="{ACCENT}" stop-opacity="0"/><stop offset=".5" stop-color="{ACCENT}" stop-opacity=".12"/><stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></linearGradient>
    <clipPath id="c"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12"/></clipPath>
  </defs>
  <g class="card">
    <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="{CARD}" stroke="{LINE}" stroke-width="1.5"/>
    <g clip-path="url(#c)"><rect class="shine" x="0" y="0" width="140" height="{h}" fill="url(#s)"/></g>
    <rect x="1" y="18" width="3" height="26" rx="1.5" fill="{ACCENT}"/>
    <text x="22" y="38" class="title">{esc(name)}</text>
    <text x="22" y="66" class="desc">{desc}</text>
    <circle cx="28" cy="128" r="5" fill="{color}"/>
    <text x="40" y="132" class="meta">{esc(lang)}   ★ {repo.get('stargazers_count', 0)}   ⑂ {repo.get('forks_count', 0)}</text>
  </g>
</svg>
"""


def contributions_last_year():
    page = get(f"https://github.com/users/{USER}/contributions", raw=True)
    m = re.search(r"([\d,]+)\s+contributions?\s+in the last year", page)
    return int(m.group(1).replace(",", "")) if m else 0


def search_count(q):
    return get(f"https://api.github.com/search/issues?q={q}&per_page=1")["total_count"]


def merged_prs_md():
    q = f"author:{USER}+type:pr+is:merged+-user:{USER}"
    items = get(f"https://api.github.com/search/issues?q={q}&sort=created&order=desc&per_page=6")["items"]
    if not items:
        return "_No merged pull requests to other projects yet._"
    rows = []
    for it in items:
        repo = it["repository_url"].split("/repos/")[1]
        merged = (it.get("pull_request", {}).get("merged_at") or it["closed_at"] or "")[:10]
        rows.append(f"- 🟣 **[{esc(it['title'])}]({it['html_url']})** in [`{repo}`](https://github.com/{repo}) · <sub>{merged}</sub>")
    return "\n".join(rows)


def main():
    ASSETS.mkdir(exist_ok=True)
    user = get(f"https://api.github.com/users/{USER}")
    repos = {r["name"]: r for r in get(f"https://api.github.com/users/{USER}/repos?per_page=100")}

    stats = {
        "Contributions · 1 yr": f"{contributions_last_year():,}",
        "PRs merged": search_count(f"author:{USER}+type:pr+is:merged"),
        "PRs opened": search_count(f"author:{USER}+type:pr"),
        "Public repos": user["public_repos"],
    }
    (ASSETS / "stats.svg").write_text(stats_svg(stats), encoding="utf-8")

    for i, (name, pitch) in enumerate(FEATURED.items()):
        repo = repos.get(name, {"name": name})
        (ASSETS / f"card-{name.strip('-').lower()}.svg").write_text(card_svg(repo, pitch, i), encoding="utf-8")

    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    text = re.sub(r"(<!--MERGED-PRS:START-->).*?(<!--MERGED-PRS:END-->)",
                  lambda m: f"{m.group(1)}\n{merged_prs_md()}\n{m.group(2)}", text, flags=re.S)
    readme.write_text(text, encoding="utf-8")
    print("stats:", stats)


if __name__ == "__main__":
    main()
