"""Draws the stats card in assets/, in dark and light. Standard library only.

With GITHUB_TOKEN set, the live numbers come from the GitHub API; otherwise the defaults below are used.
"""
import datetime, json, os, urllib.request
from html import escape
from pathlib import Path

USER = "magnuls"
NYU_START = datetime.date(2024, 9, 1)
repos, contributions = 19, 630

if token := os.environ.get("GITHUB_TOKEN"):
    query = """query($u:String!){user(login:$u){
      repositories(ownerAffiliations:OWNER,privacy:PUBLIC){totalCount}
      contributionsCollection{contributionCalendar{totalContributions}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": {"u": USER}}).encode(),
        {"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    user = json.load(urllib.request.urlopen(req))["data"]["user"]
    repos = user["repositories"]["totalCount"]
    contributions = user["contributionsCollection"]["contributionCalendar"]["totalContributions"]

today = datetime.date.today()
months = (today.year - NYU_START.year) * 12 + today.month - NYU_START.month
y, m = divmod(months, 12)
uptime = f"{y} year{'s' * (y != 1)}, {m} month{'s' * (m != 1)} at NYU"

# (section title,) starts a section, None is a blank line, (key, value) is a row
ROWS = [
    ("mag@nyu",),
    ("OS", "macOS"),
    ("Uptime", uptime),
    ("Host", "New York University"),
    ("Kernel", "Honors Math + CS, class of 2029"),
    ("Shell", "Alacritty + tmux"),
    ("IDE", "Neovim"),
    None,
    ("Languages.Programming", "C++, Python, Lua"),
    ("Languages.Real", "English, Mandarin (learning)"),
    ("Hobbies", "Climbing, competitive coding"),
    None,
    ("Benchmarks",),
    ("L1 cache load", "0.68 ns"),
    ("Order book update", "40.5 ns"),
    ("SPSC queue round trip", "146.5 ns"),
    None,
    ("Contact",),
    ("LinkedIn", "magnus-picataggio"),
    ("Codeforces", "magnuls"),
    None,
    ("GitHub",),
    ("Repos", str(repos)),
    ("Contributions", f"{contributions:,} in the last year"),
]
THEMES = {
    "dark": dict(ink="#f0f6fc", key="#b39dff", val="#e6edf3", dim="#59636e"),
    "light": dict(ink="#1f2328", key="#6a45d8", val="#1f2328", dim="#a3acb6"),
}
COLS, CW, LH, SIZE = 52, 7.8, 17.5, 13
W, H = round(COLS * CW), round(len(ROWS) * LH + 6)
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"


def text(x, y, s, color, bold=False):
    # textLength pins every run to the character grid, whatever monospace font the viewer has
    weight = ' font-weight="700"' if bold else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" fill="{color}" textLength="{len(s) * CW:.1f}" '
            f'lengthAdjust="spacingAndGlyphs"{weight} xml:space="preserve">{escape(s)}</text>')


def header(y, title, width, c):
    return text(0, y, title, c["ink"], True) + f'<path d="M{(len(title) + 1) * CW:.1f} {y - 4.5}H{width}" stroke="{c["dim"]}"/>'


def save(name, theme, width, height, label, body):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" '
           f'aria-label="{escape(label, quote=True)}" font-family="{FONT}" font-size="{SIZE}">{"".join(body)}</svg>\n')
    Path(__file__).parent.parent.joinpath("assets", f"{name}-{theme}.svg").write_text(svg)


for theme, c in THEMES.items():
    out = []
    for i, row in enumerate(ROWS):
        y = i * LH + 14
        if row is None:
            continue
        if len(row) == 1:
            out.append(header(y, row[0], W, c))
            continue
        k, v = row
        dots = COLS - len(k) - len(v) - 3
        assert dots > 1, f"row too long: {k}"
        out += [text(0, y, k + ":", c["key"], True), text((len(k) + 2) * CW, y, "." * dots, c["dim"]), text(W - len(v) * CW, y, v, c["val"])]
    save("stats", theme, W, H, "; ".join(f"{r[0]}: {r[1]}" for r in ROWS if r and len(r) == 2), out)
