#!/usr/bin/env python3
"""Generate the glowing UPSTREAM OPEN SOURCE // MERGED CONTRIBUTIONS SVG grouped by repository."""

import json
import textwrap
from collections import OrderedDict
from pathlib import Path
from xml.sax.saxutils import escape

W = 1200

C_BG = "#05070b"
C_CARD = "#0f1622"
C_PURPLE = "#a371f7"
C_PURPLE_BRIGHT = "#c297ff"
C_GOLD_BRIGHT = "#f7d77d"
C_GREEN_BRIGHT = "#56d364"
C_CRIMSON = "#f05252"
C_ICE = "#79c0ff"
C_WHITE = "#edf2f7"
C_MUTED = "#9ba6b5"


def fmt_stars(n: int) -> str:
    return f"★{n:,}"


def group_by_repo(items: list) -> list:
    groups = OrderedDict()
    for x in items:
        repo = x["repo"]
        if repo not in groups:
            groups[repo] = {
                "repo": repo,
                "stars": x["stars"],
                "language": x["language"],
                "prs": [],
                "additions": 0,
                "deletions": 0,
                "changed_files": 0,
                "commits": 0,
            }
        g = groups[repo]
        g["stars"] = max(g["stars"], x["stars"])
        g["prs"].append(x)
        g["additions"] += x["additions"]
        g["deletions"] += x["deletions"]
        g["changed_files"] += x["changed_files"]
        g["commits"] += x["commits"]
    return list(groups.values())


def generate_oss_svg(items: list) -> str:
    repos = group_by_repo(items)
    total_prs = len(items)
    total_stars = sum(r["stars"] for r in repos)
    total_add = sum(r["additions"] for r in repos)
    total_del = sum(r["deletions"] for r in repos)
    total_files = sum(r["changed_files"] for r in repos)

    max_prs_in_card = max(len(r["prs"]) for r in repos)
    card_w = (W - 40 - (len(repos) - 1) * 19) / len(repos)
    card_h = 204 if max_prs_in_card == 1 else 166 + max_prs_in_card * 58
    H = 100 + card_h + 24

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" height="100%" role="img" aria-label="Merged Open Source Contributions">',
        f"""
  <defs>
    <pattern id="oss-grid" width="30" height="30" patternUnits="userSpaceOnUse">
      <path d="M 30 0 L 0 0 0 30" fill="none" stroke="#111a28" stroke-width="0.8"/>
    </pattern>
    <radialGradient id="oss-aura" cx="50%" cy="50%" r="60%">
      <stop offset="0%" stop-color="{C_PURPLE}" stop-opacity="0.18"/>
      <stop offset="65%" stop-color="{C_GOLD_BRIGHT}" stop-opacity="0.04"/>
      <stop offset="100%" stop-color="{C_BG}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="oss-hdr" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0e1320"/>
      <stop offset="50%" stop-color="#1a1730"/>
      <stop offset="100%" stop-color="#0e1320"/>
    </linearGradient>
    <linearGradient id="oss-sweep" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{C_PURPLE_BRIGHT}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{C_PURPLE_BRIGHT}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{C_GOLD_BRIGHT}" stop-opacity="0"/>
    </linearGradient>
    <filter id="oss-glow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="2.8" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="oss-soft" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="1.8" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <style>
    .mono {{ font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace; }}
    .sans {{ font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }}
    .dash-flow {{ stroke-dasharray: 7 9; animation: dashMove 1.8s linear infinite; }}
    .pulse-m {{ animation: pulseM 2.2s ease-in-out infinite; }}
    .card-link {{ cursor: pointer; text-decoration: none; }}
    .card-link:hover .oss-shell {{ stroke: {C_GOLD_BRIGHT}; stroke-width: 2; }}
    @keyframes dashMove {{ to {{ stroke-dashoffset: -48; }} }}
    @keyframes pulseM {{ 0%, 100% {{ opacity: 0.65; }} 50% {{ opacity: 1; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .dash-flow, .pulse-m {{ animation: none !important; }}
    }}
  </style>

  <rect width="{W}" height="{H}" rx="8" fill="{C_BG}"/>
  <rect width="{W}" height="{H}" rx="8" fill="url(#oss-grid)" opacity="0.9"/>
  <ellipse cx="600" cy="{H/2:.0f}" rx="560" ry="{H*0.46:.0f}" fill="url(#oss-aura)"/>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="none" stroke="{C_PURPLE}" stroke-opacity="0.48" stroke-width="1.5"/>

  <!-- Header Strip -->
  <rect x="20" y="16" width="{W-40}" height="64" rx="7" fill="url(#oss-hdr)" stroke="{C_PURPLE}" stroke-opacity="0.5" stroke-width="1.3"/>
  <rect x="20" y="16" width="220" height="2.2" fill="url(#oss-sweep)">
    <animate attributeName="x" values="20;960;20" dur="5.4s" repeatCount="indefinite"/>
  </rect>
  <circle cx="48" cy="40" r="5" fill="none" stroke="{C_PURPLE_BRIGHT}" stroke-width="2" filter="url(#oss-soft)"/>
  <circle cx="48" cy="58" r="5" fill="none" stroke="{C_PURPLE_BRIGHT}" stroke-width="2"/>
  <circle cx="62" cy="52" r="5" fill="{C_PURPLE_BRIGHT}" filter="url(#oss-glow)"/>
  <path d="M 48 45 L 48 53 M 48 45 C 48 51, 56 52, 58 52" fill="none" stroke="{C_PURPLE_BRIGHT}" stroke-width="1.8"/>

  <text x="80" y="44" class="mono" font-size="16" font-weight="700" fill="{C_WHITE}" letter-spacing="1.4">UPSTREAM OPEN SOURCE // MERGED CONTRIBUTIONS</text>
  <text x="80" y="64" class="mono" font-size="11" fill="{C_PURPLE_BRIGHT}" letter-spacing="0.6">{total_prs} MERGED PRS ACROSS {len(repos)} UPSTREAM REPOS • STATIC ANALYSIS &amp; QUANT LIBRARIES</text>

  <!-- Summary Telemetry Pills -->
  <g transform="translate(744, 26)">
    <rect x="0" y="0" width="122" height="44" rx="5" fill="#0b0f18" stroke="{C_PURPLE_BRIGHT}" stroke-opacity="0.7" filter="url(#oss-soft)"/>
    <text x="61" y="16" text-anchor="middle" class="mono" font-size="9" fill="{C_MUTED}">MERGED PRS</text>
    <text x="61" y="35" text-anchor="middle" class="mono" font-size="16" font-weight="700" fill="{C_PURPLE_BRIGHT}">{total_prs}</text>

    <rect x="132" y="0" width="128" height="44" rx="5" fill="#0b0f18" stroke="{C_GOLD_BRIGHT}" stroke-opacity="0.7"/>
    <text x="196" y="16" text-anchor="middle" class="mono" font-size="9" fill="{C_MUTED}">UNIQUE STARS</text>
    <text x="196" y="35" text-anchor="middle" class="mono" font-size="15.5" font-weight="700" fill="{C_GOLD_BRIGHT}">{total_stars/1000:.1f}K★</text>

    <rect x="270" y="0" width="148" height="44" rx="5" fill="#0b0f18" stroke="{C_GREEN_BRIGHT}" stroke-opacity="0.7"/>
    <text x="344" y="16" text-anchor="middle" class="mono" font-size="9" fill="{C_MUTED}">DIFF ({total_files} FILES)</text>
    <text x="344" y="35" text-anchor="middle" class="mono" font-size="13.5" font-weight="700" fill="{C_GREEN_BRIGHT}">+{total_add:,} <tspan fill="{C_CRIMSON}">-{total_del}</tspan></text>
  </g>
""",
    ]

    accents = [C_PURPLE_BRIGHT, C_GOLD_BRIGHT, C_ICE]
    start_x = 20
    cy = 100
    gap = 19

    for i, r in enumerate(repos):
        cx = start_x + i * (card_w + gap)
        accent = accents[i % len(accents)]
        pr_count = len(r["prs"])
        badge_txt = f"{pr_count} MERGED" if pr_count > 1 else "MERGED"
        badge_w = 92 if pr_count > 1 else 78
        latest_date = r["prs"][0]["merged_at"][:10]
        pipe_d = f"M {cx+18:.1f} {cy+card_h-22:.1f} L {cx+card_w-18:.1f} {cy+card_h-22:.1f}"
        dur = 2.0 + i * 0.45

        pr_blocks = []
        y_cursor = cy + 98
        for pr in r["prs"]:
            wrapped = textwrap.wrap(pr["title"], width=42)[:2]
            l1 = escape(wrapped[0]) if wrapped else ""
            l2 = escape(wrapped[1]) if len(wrapped) > 1 else ""
            pr_blocks.append(f"""
    <a href="{escape(pr['url'])}" target="_blank" rel="noopener noreferrer" class="card-link">
      <title>{escape(r['repo'])}#{pr['number']} — {escape(pr['title'])}</title>
      <rect x="{cx+16:.1f}" y="{y_cursor-12:.1f}" width="{card_w-32:.1f}" height="52" rx="5" fill="#141d2c" stroke="{accent}" stroke-opacity="0.3" stroke-width="1"/>
      <text x="{cx+26:.1f}" y="{y_cursor+4:.1f}" class="mono" font-size="10" font-weight="700" fill="{C_GOLD_BRIGHT}">PR #{pr['number']}</text>
      <text x="{cx+86:.1f}" y="{y_cursor+4:.1f}" class="mono" font-size="9.5" fill="{C_GREEN_BRIGHT}">+{pr['additions']} <tspan fill="{C_CRIMSON}">-{pr['deletions']}</tspan></text>
      <text x="{cx+card_w-26:.1f}" y="{y_cursor+4:.1f}" text-anchor="end" class="mono" font-size="9" fill="{C_MUTED}">{pr['merged_at'][:10]}</text>
      <text x="{cx+26:.1f}" y="{y_cursor+20:.1f}" class="sans" font-size="10.8" font-weight="600" fill="{C_WHITE}">{l1}</text>
      <text x="{cx+26:.1f}" y="{y_cursor+34:.1f}" class="sans" font-size="10.8" fill="{C_MUTED}">{l2}</text>
    </a>""")
            y_cursor += 58

        parts.append(f"""
  <g id="oss-repo-{r['repo'].replace('/', '-')}">
    <rect class="oss-shell" x="{cx:.1f}" y="{cy}" width="{card_w:.1f}" height="{card_h}" rx="7" fill="{C_CARD}" stroke="{accent}" stroke-opacity="0.62" stroke-width="1.5"/>
    <rect x="{cx:.1f}" y="{cy}" width="5" height="{card_h}" rx="2" fill="{C_PURPLE_BRIGHT}"/>

    <!-- Top Row -->
    <rect x="{cx+18:.1f}" y="{cy+16}" width="{badge_w}" height="22" rx="4" fill="#231738" stroke="{C_PURPLE_BRIGHT}" stroke-opacity="0.85" stroke-width="1.1"/>
    <circle cx="{cx+30:.1f}" cy="{cy+27}" r="3.5" fill="{C_PURPLE_BRIGHT}" class="pulse-m" filter="url(#oss-glow)"/>
    <text x="{cx+40:.1f}" y="{cy+31}" class="mono" font-size="9.5" font-weight="700" fill="{C_PURPLE_BRIGHT}">{badge_txt}</text>
    <text x="{cx+card_w-18:.1f}" y="{cy+31}" text-anchor="end" class="mono" font-size="10" fill="{C_MUTED}">{latest_date}</text>

    <!-- Repo & Aggregate Stats -->
    <text x="{cx+18:.1f}" y="{cy+58}" class="mono" font-size="14.5" font-weight="700" fill="{C_WHITE}">{escape(r['repo'])}</text>
    <text x="{cx+18:.1f}" y="{cy+76}" class="mono" font-size="10.5" fill="{accent}">{escape(r['language'])} • {fmt_stars(r['stars'])} • {r['commits']} commit{'s' if r['commits'] != 1 else ''}</text>

    <!-- Grouped PR Entries -->
    {"".join(pr_blocks)}

    <!-- Card Footer Totals -->
    <text x="{cx+18:.1f}" y="{cy+card_h-38}" class="mono" font-size="11" font-weight="700" fill="{C_GREEN_BRIGHT}">+{r['additions']:,}</text>
    <text x="{cx+74:.1f}" y="{cy+card_h-38}" class="mono" font-size="11" font-weight="700" fill="{C_CRIMSON}">-{r['deletions']}</text>
    <text x="{cx+114:.1f}" y="{cy+card_h-38}" class="mono" font-size="10" fill="{C_MUTED}">• {r['changed_files']} files</text>
    <text x="{cx+card_w-18:.1f}" y="{cy+card_h-38}" text-anchor="end" class="mono" font-size="9.8" font-weight="700" fill="{accent}">{pr_count} PR{'S' if pr_count != 1 else ''} MERGED</text>

    <!-- Merge Rail Animation -->
    <path d="{pipe_d}" fill="none" stroke="#1e2738" stroke-width="3"/>
    <path d="{pipe_d}" fill="none" stroke="{C_PURPLE_BRIGHT}" stroke-opacity="0.72" stroke-width="1.4" class="dash-flow"/>
    <circle cx="{cx+18:.1f}" cy="{cy+card_h-22}" r="4.2" fill="#0b0f18" stroke="{accent}" stroke-width="1.5"/>
    <circle cx="{cx+card_w-18:.1f}" cy="{cy+card_h-22}" r="4.8" fill="{C_PURPLE_BRIGHT}" filter="url(#oss-glow)" class="pulse-m"/>
    <circle r="3" fill="{C_GOLD_BRIGHT}" filter="url(#oss-soft)">
      <animateMotion dur="{dur:.2f}s" repeatCount="indefinite" path="{pipe_d}"/>
    </circle>
    <rect x="-2.2" y="-2.2" width="4.4" height="4.4" rx="1" fill="{C_WHITE}">
      <animateMotion dur="{dur*1.45:.2f}s" begin="-0.9s" repeatCount="indefinite" path="{pipe_d}"/>
    </rect>
  </g>
""")

    parts.append("</svg>")
    return "\n".join(parts)


def main():
    root = Path(__file__).resolve().parent.parent
    data = json.loads((root / "assets" / "factory" / "oss-contributions.json").read_text(encoding="utf-8"))
    out = root / "assets" / "factory" / "oss-merges.svg"
    svg = generate_oss_svg(data)
    out.write_text(svg, encoding="utf-8")
    print(f"Generated {out} ({len(svg):,} bytes)")


if __name__ == "__main__":
    main()
