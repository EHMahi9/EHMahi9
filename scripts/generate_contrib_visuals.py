#!/usr/bin/env python3
"""Generate custom animated Jade Aurora Midnight GitHub contribution SVGs.

Uses live GitHub GraphQL contribution data (zero external Python dependencies):
  - assets/contribution-skyline.svg  (3D Isometric Cyber-City Skyline)
  - assets/contribution-pitch.svg    (Tactical Football Pitch Heatmap & Passing Network)
"""

from __future__ import annotations

import argparse
import json
import os
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
USERNAME = os.environ.get("GITHUB_PROFILE_USER", "EHMahi9")

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
            weekday
          }
        }
      }
    }
  }
}
"""


def fetch_calendar(login: str, token: str) -> dict:
    body = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": login}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "ehmahi9-profile-visuals/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if "errors" in payload:
        raise RuntimeError(f"GraphQL error: {payload['errors']}")
    return payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def color_for_iso(count: int) -> tuple[str, str, str]:
    if count == 0:
        return ("#0A1F1B", "#0E2A24", "#061411")
    if count <= 2:
        return ("#0F4C45", "#115E59", "#0B3A35")
    if count <= 6:
        return ("#14B8A6", "#0D9488", "#0F766E")
    if count <= 14:
        return ("#34D399", "#10B981", "#059669")
    return ("#CCFBF1", "#5EEAD4", "#2DD4BF")


def flat_color(count: int) -> str:
    if count == 0:
        return "#0B221D"
    if count <= 2:
        return "#0F544C"
    if count <= 6:
        return "#14B8A6"
    if count <= 14:
        return "#34D399"
    return "#99F6E4"


def render_skyline(calendar: dict) -> str:
    w_svg, h_svg = 1200, 390
    total = int(calendar["totalContributions"])
    weeks = calendar["weeks"]
    max_c = max(
        (day["contributionCount"] for wk in weeks for day in wk["contributionDays"]),
        default=0,
    )

    tile_dx_w, tile_dy_w = 14.5, -1.55
    tile_dx_d, tile_dy_d = -10.5, 13.0
    base_x, base_y = 240, 232

    blocks: list[str] = []
    beacons: list[str] = []

    for weekday in range(7):
        for w_idx, week in enumerate(weeks):
            match = [x for x in week["contributionDays"] if x["weekday"] == weekday]
            c = match[0]["contributionCount"] if match else 0
            cx = base_x + w_idx * tile_dx_w + weekday * tile_dx_d
            cy = base_y + w_idx * tile_dy_w + weekday * tile_dy_d
            height = 3.0 if c == 0 else min(115.0, 8.0 + (c ** 0.72) * 7.2)
            top_c, left_c, right_c = color_for_iso(c)

            p1 = (cx, cy - height)
            p2 = (cx + 6.4, cy - 3.3 - height)
            p3 = (cx + 12.8, cy - height)
            p4 = (cx + 6.4, cy + 3.3 - height)
            b1 = (cx, cy)
            b3 = (cx + 12.8, cy)
            b4 = (cx + 6.4, cy + 3.3)

            def pts(arr: list[tuple[float, float]]) -> str:
                return " ".join(f"{x:.1f},{y:.1f}" for x, y in arr)

            op = "0.55" if c == 0 else "0.96"
            blocks.append(f'<g opacity="{op}">')
            blocks.append(
                f'<polygon points="{pts([p1, p4, b4, b1])}" fill="{left_c}" stroke="#04110D" stroke-width="0.35"/>'
            )
            blocks.append(
                f'<polygon points="{pts([p4, p3, b3, b4])}" fill="{right_c}" stroke="#04110D" stroke-width="0.35"/>'
            )
            blocks.append(
                f'<polygon points="{pts([p1, p2, p3, p4])}" fill="{top_c}" stroke="#04110D" stroke-width="0.35"/>'
            )
            blocks.append("</g>")

            if c >= 18:
                delay = (w_idx * 0.23 + weekday * 0.4) % 3.2
                beacons.append(
                    f'<line x1="{cx + 6.4:.1f}" y1="{cy - height - 2:.1f}" x2="{cx + 6.4:.1f}" y2="{cy - height - 16:.1f}" stroke="#99F6E4" stroke-opacity="0.45" stroke-width="0.7"/>'
                    f'<circle cx="{cx + 6.4:.1f}" cy="{cy - height - 1.5:.1f}" r="2.2" fill="#FFFFFF" filter="url(#c1-glow)">'
                    f'<animate attributeName="opacity" values="1;0.15;1" dur="2.2s" begin="{delay:.2f}s" repeatCount="indefinite"/></circle>'
                )

    grid_lines = "".join(f'<line x1="0" y1="{y}" x2="{w_svg}" y2="{y}"/>' for y in range(60, h_svg, 36))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w_svg}" height="{h_svg}" viewBox="0 0 {w_svg} {h_svg}">
  <defs>
    <linearGradient id="c1-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#030A08"/>
      <stop offset="55%" stop-color="#081C18"/>
      <stop offset="100%" stop-color="#040D0F"/>
    </linearGradient>
    <radialGradient id="c1-glowbg" cx="62%" cy="54%" r="48%">
      <stop offset="0%" stop-color="#2DD4BF" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#2DD4BF" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="c1-scan" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#34D399" stop-opacity="0"/>
      <stop offset="50%" stop-color="#99F6E4" stop-opacity="0.24"/>
      <stop offset="100%" stop-color="#34D399" stop-opacity="0"/>
    </linearGradient>
    <filter id="c1-glow" x="-80%" y="-80%" width="260%" height="260%">
      <feGaussianBlur stdDeviation="2.4" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <clipPath id="c1-clip"><rect width="{w_svg}" height="{h_svg}" rx="18"/></clipPath>
  </defs>
  <g clip-path="url(#c1-clip)">
    <rect width="{w_svg}" height="{h_svg}" fill="url(#c1-bg)"/>
    <rect width="{w_svg}" height="{h_svg}" fill="url(#c1-glowbg)"/>
    <g stroke="#2DD4BF" stroke-opacity="0.06" stroke-width="1">{grid_lines}</g>

    <text x="42" y="48" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5" font-weight="700" fill="#5EEAD4" letter-spacing="2">ISOMETRIC CONTRIBUTION SKYLINE · {len(weeks)} WEEKS LIVE</text>
    <text x="42" y="86" font-family="'Segoe UI', Inter, Arial, sans-serif" font-size="34" font-weight="800" fill="#F8FAFC">{total} <tspan font-size="16" font-weight="500" fill="#94A3B8">contributions</tspan></text>
    <text x="1158" y="48" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11" fill="#34D399">PEAK DAY · {max_c} COMMITS ●</text>

    {"".join(blocks)}
    {"".join(beacons)}

    <rect x="-120" y="0" width="90" height="{h_svg}" fill="url(#c1-scan)">
      <animate attributeName="x" values="-120;{w_svg + 40}" dur="5.6s" repeatCount="indefinite"/>
    </rect>

    <g transform="translate(950, 352)" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10" fill="#94A3B8">
      <text x="-8" y="10" text-anchor="end">LESS</text>
      <rect x="0" y="0" width="12" height="12" rx="2" fill="#0B221D"/>
      <rect x="17" y="0" width="12" height="12" rx="2" fill="#0F544C"/>
      <rect x="34" y="0" width="12" height="12" rx="2" fill="#14B8A6"/>
      <rect x="51" y="0" width="12" height="12" rx="2" fill="#34D399"/>
      <rect x="68" y="0" width="12" height="12" rx="2" fill="#CCFBF1"/>
      <text x="88" y="10">MORE</text>
    </g>
    <text x="42" y="362" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10" fill="#64748B">AUTO-SYNCED DAILY FROM GITHUB GRAPHQL · @{USERNAME}</text>
  </g>
  <rect x="0.75" y="0.75" width="{w_svg - 1.5}" height="{h_svg - 1.5}" rx="17.5" fill="none" stroke="#2DD4BF" stroke-opacity="0.32" stroke-width="1"/>
</svg>
"""


def render_pitch(calendar: dict) -> str:
    w_svg, h_svg = 1200, 340
    total = int(calendar["totalContributions"])
    weeks = calendar["weeks"]
    px0, py0, pw, ph = 52, 74, 1096, 224
    cw = pw / max(len(weeks), 1)
    ch = ph / 7

    tiles: list[str] = []
    peaks: list[tuple[float, float, int]] = []
    for wi, week in enumerate(weeks):
        for d in week["contributionDays"]:
            c = d["contributionCount"]
            if c == 0:
                continue
            cx = px0 + wi * cw + cw / 2
            cy = py0 + d["weekday"] * ch + ch / 2
            r = min(14.0, 3.2 + (c ** 0.65) * 1.1)
            fill = flat_color(c)
            op = min(0.88, 0.22 + c * 0.04)
            tiles.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{fill}" fill-opacity="{op:.2f}"/>')
            if c >= 18:
                peaks.append((cx, cy, c))

    peaks.sort(key=lambda t: t[2], reverse=True)
    top = sorted(peaks[:7], key=lambda t: t[0])
    arcs: list[str] = []
    arc_parts: list[str] = []
    for i in range(len(top) - 1):
        x1, y1, _ = top[i]
        x2, y2, _ = top[i + 1]
        mx, my = (x1 + x2) / 2, min(y1, y2) - 24
        d = f"M {x1:.1f},{y1:.1f} Q {mx:.1f},{my:.1f} {x2:.1f},{y2:.1f}"
        arcs.append(
            f'<path d="{d}" fill="none" stroke="#99F6E4" stroke-width="1.3" stroke-opacity="0.58" stroke-dasharray="5 7">'
            f'<animate attributeName="stroke-dashoffset" from="24" to="0" dur="1.8s" repeatCount="indefinite"/></path>'
        )
        arc_parts.append(d)

    ball_path = " ".join(arc_parts)
    stripes = "".join(
        f'<rect x="{px0 + i * (pw / 12):.1f}" y="{py0}" width="{pw / 12:.1f}" height="{ph}" '
        f'fill="#10B981" fill-opacity="{0.055 if i % 2 == 0 else 0.02}"/>'
        for i in range(12)
    )
    peak_nodes = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="#FFFFFF" filter="url(#c3-glow)"/>' for x, y, _ in top)
    ball_svg = (
        f'<circle r="5" fill="#99F6E4" filter="url(#c3-glow)">'
        f'<animateMotion dur="5s" repeatCount="indefinite" path="{ball_path}"/></circle>'
        if ball_path
        else ""
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w_svg}" height="{h_svg}" viewBox="0 0 {w_svg} {h_svg}">
  <defs>
    <linearGradient id="c3-bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#040C0A"/>
      <stop offset="50%" stop-color="#071C16"/>
      <stop offset="100%" stop-color="#040D0B"/>
    </linearGradient>
    <filter id="c3-glow" x="-80%" y="-80%" width="260%" height="260%">
      <feGaussianBlur stdDeviation="2.8" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <clipPath id="c3-clip"><rect width="{w_svg}" height="{h_svg}" rx="18"/></clipPath>
  </defs>
  <g clip-path="url(#c3-clip)">
    <rect width="{w_svg}" height="{h_svg}" fill="url(#c3-bg)"/>
    <text x="52" y="46" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="11.5" font-weight="700" fill="#5EEAD4" letter-spacing="2">TACTICAL PITCH HEATMAP &amp; PASSING NETWORK</text>
    <text x="1148" y="46" text-anchor="end" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="12" font-weight="700" fill="#F8FAFC">{total} TOUCHES · ROLLING 53W</text>

    <g>{stripes}</g>
    <g fill="none" stroke="#5EEAD4" stroke-opacity="0.30" stroke-width="1.4">
      <rect x="{px0}" y="{py0}" width="{pw}" height="{ph}" rx="6"/>
      <line x1="{w_svg / 2}" y1="{py0}" x2="{w_svg / 2}" y2="{py0 + ph}"/>
      <circle cx="{w_svg / 2}" cy="{py0 + ph / 2}" r="48"/>
      <circle cx="{w_svg / 2}" cy="{py0 + ph / 2}" r="3" fill="#5EEAD4"/>
      <rect x="{px0}" y="{py0 + ph / 2 - 62}" width="92" height="124"/>
      <rect x="{px0 + pw - 92}" y="{py0 + ph / 2 - 62}" width="92" height="124"/>
      <rect x="{px0}" y="{py0 + ph / 2 - 30}" width="32" height="60"/>
      <rect x="{px0 + pw - 32}" y="{py0 + ph / 2 - 30}" width="32" height="60"/>
    </g>

    {"".join(tiles)}
    {"".join(arcs)}
    {peak_nodes}
    {ball_svg}

    <text x="52" y="320" font-family="ui-monospace, SFMono-Regular, Menlo, monospace" font-size="10" fill="#94A3B8">Every commit is a pass · Peak sprint days linked by live passing arcs</text>
  </g>
  <rect x="0.75" y="0.75" width="{w_svg - 1.5}" height="{h_svg - 1.5}" rx="17.5" fill="none" stroke="#2DD4BF" stroke-opacity="0.32" stroke-width="1"/>
</svg>
"""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, help="Optional GraphQL JSON file for offline/local runs")
    args = parser.parse_args()

    if args.input:
        raw = json.loads(args.input.read_text(encoding="utf-8"))
        calendar = raw["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    else:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if not token:
            raise SystemExit("GITHUB_TOKEN is required when --input is not provided.")
        calendar = fetch_calendar(USERNAME, token)

    ASSETS.mkdir(parents=True, exist_ok=True)
    skyline = ASSETS / "contribution-skyline.svg"
    pitch = ASSETS / "contribution-pitch.svg"
    skyline.write_text(render_skyline(calendar), encoding="utf-8")
    pitch.write_text(render_pitch(calendar), encoding="utf-8")
    print(f"Generated {skyline.name} and {pitch.name} (total={calendar['totalContributions']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
