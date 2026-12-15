import json
import os
import re
import sys
import urllib.request
from pathlib import Path

USER = "00fr3szuuu"
WAKATIME = "b665d1c4-43b1-4b9a-8376-b43adb7f7691"
FONT = "'Segoe UI', Ubuntu, 'Helvetica Neue', Arial, sans-serif"
HERE = Path(__file__).parent
OUT = Path(sys.argv[1] if len(sys.argv) > 1 else "dist")


def fetch(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent": "profile-stats", **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


def spaced(n):
    return f"{n:,}".replace(",", " ")


def visits():
    svg = fetch(f"https://komarev.com/ghpvc/?username={USER}&style=flat")
    nums = re.findall(r">([\d,]+)</text>", svg)
    return spaced(int(nums[-1].replace(",", "")))


def coding():
    data = json.loads(fetch(f"https://img.shields.io/wakatime/user/{WAKATIME}.json"))
    m = re.search(r"([\d,]+)\s*hrs?", data.get("value", ""))
    return f"{spaced(int(m.group(1).replace(',', '')))} h" if m else "?"


def followers():
    headers = {}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = json.loads(fetch(f"https://api.github.com/users/{USER}", headers))
    return spaced(int(data["followers"]))


def safe(fn):
    try:
        return fn()
    except Exception as e:
        print(f"{fn.__name__}: {e}")
        return "?"


EYE = '''<path fill="none" stroke="{c}" stroke-width="2.2" stroke-linejoin="round" d="M1.5 12S5.5 4.5 12 4.5 22.5 12 22.5 12 18.5 19.5 12 19.5 1.5 12 1.5 12Z"/>
      <circle cx="12" cy="12" r="3.6" fill="{c}"/>'''


def tile(file, value, label, color, icon):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="230" height="64" viewBox="0 0 230 64" font-family="{FONT}">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#0b1424"/>
      <stop offset="1" stop-color="#0d1b33"/>
    </linearGradient>
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0" stop-color="{color}" stop-opacity="0.9"/>
      <stop offset="1" stop-color="{color}" stop-opacity="0.25"/>
    </linearGradient>
    <radialGradient id="glow" cx="0.15" cy="0.5" r="0.6">
      <stop offset="0" stop-color="{color}" stop-opacity="0.22"/>
      <stop offset="1" stop-color="{color}" stop-opacity="0"/>
    </radialGradient>
  </defs>
  <rect x="1" y="1" width="228" height="62" rx="16" fill="url(#bg)"/>
  <rect x="1" y="1" width="228" height="62" rx="16" fill="url(#glow)"/>
  <rect x="1" y="1" width="228" height="62" rx="16" fill="none" stroke="url(#edge)" stroke-width="1.6"/>
  <g transform="translate(18,14)">
    <rect width="36" height="36" rx="10" fill="{color}" fill-opacity="0.14"/>
    <g transform="translate(6,6)">
      {icon}
    </g>
  </g>
  <text x="68" y="30" font-size="19" font-weight="800" fill="#ffffff">{value}</text>
  <text x="68" y="48" font-size="12.5" fill="#8fa3bf">{label}</text>
</svg>
'''
    (OUT / file).write_text(svg, encoding="utf-8")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    gh = (HERE / "icons" / "github.path").read_text(encoding="utf-8").strip()
    wk = (HERE / "icons" / "wakatime.path").read_text(encoding="utf-8").strip()
    v, c, f = safe(visits), safe(coding), safe(followers)
    print("visits", v, "coding", c, "followers", f)
    tile("stats-visits.svg", v, "odwiedzin profilu", "#00B4FF", EYE.format(c="#00B4FF"))
    tile("stats-coding.svg", c, "czasu kodowania", "#A39AFF", f'<path fill="#A39AFF" d="{wk}"/>')
    tile("stats-followers.svg", f, "obserwujących", "#FFC58B", f'<path fill="#FFC58B" d="{gh}"/>')


main()
