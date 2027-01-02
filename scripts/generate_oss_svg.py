#!/usr/bin/env python3
"""Generate the glowing UPSTREAM OPEN SOURCE // MERGED CONTRIBUTIONS SVG (GitHub README compatible)."""

import json
import math
import textwrap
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


def generate_oss_svg(items: list) -> str:
    # Deduplicate upstream star counts by repo so multi-PR repos aren't double-counted
    unique_stars = {}
    for x in items:
        unique_stars[x["repo"]] = max(unique_stars.get(x["repo"], 0), x["stars"])
    total_stars = sum(unique_stars.values())
    total_add = sum(x["additions"] for x in items)
    total_del = sum(x["deletions"] for x in items)
    total_files = sum(x["changed_files"] for x in items)

    cols = 2 if len(items) >= 4 else max(1, len(items))
    rows = math.ceil(len(items) / cols)
    card_h = 186
    gap_x = 18
    gap_y = 16
    start_x = 20
    start_y = 98
    card_w = (W - 2 * start_x - (cols - 1) * gap_x) / cols
    H = start_y + rows * card_h + (rows - 1) * gap_y + 22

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
  <ellipse cx="600" cy="{H/2:.0f}" rx="560" ry="{H*0.45:.0f}" fill="url(#oss-aura)"/>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="none" stroke="{C_PURPLE}" stroke-opacity="0.48" stroke-width="1.5"/>

  <!-- Header Strip -->
  <rect x="20" y="16" width="{W-40}" height="64" rx="7" fill="url(#oss-hdr)" stroke="{C_PURPLE}" stroke-opacity="0.5" stroke-width="1.3"/>
  <rect x="20" y="16" width="220" height="2.2" fill="url(#oss-sweep)">
    <animate attributeName="x" values="20;960;20" dur="5.4s" repeatCount="indefinite"/>
  </rect>
  <!-- Git Merge Icon -->
  <circle cx="48" cy="40" r="5" fill="none" stroke="{C_PURPLE_BRIGHT}" stroke-width="2" filter="url(#oss-soft)"/>
  <circle cx="48" cy="58" r="5" fill="none" stroke="{C_PURPLE_BRIGHT}" stroke-width="2"/>
  <circle cx="62" cy="52" r="5" fill="{C_PURPLE_BRIGHT}" filter="url(#oss-glow)"/>
  <path d="M 48 45 L 48 53 M 48 45 C 48 51, 56 52, 58 52" fill="none" stroke="{C_PURPLE_BRIGHT}" stroke-width="1.8"/>

  <text x="80" y="44" class="mono" font-size="16" font-weight="700" fill="{C_WHITE}" letter-spacing="1.4">UPSTREAM OPEN SOURCE // MERGED CONTRIBUTIONS</text>
  <text x="80" y="64" class="mono" font-size="11" fill="{C_PURPLE_BRIGHT}" letter-spacing="0.6">VERIFIED UPSTREAM MERGES • STATIC ANALYSIS &amp; QUANT LIBRARIES</text>

  <!-- Summary Telemetry Pills -->
  <g transform="translate(744, 26)">
    <rect x="0" y="0" width="122" height="44" rx="5" fill="#0b0f18" stroke="{C_PURPLE_BRIGHT}" stroke-opacity="0.7" filter="url(#oss-soft)"/>
    <text x="61" y="16" text-anchor="middle" class="mono" font-size="9" fill="{C_MUTED}">MERGED PRS</text>
    <text x="61" y="35" text-anchor="middle" class="mono" font-size="16" font-weight="700" fill="{C_PURPLE_BRIGHT}">{len(items)}</text>

    <rect x="132" y="0" width="128" height="44" rx="5" fill="#0b0f18" stroke="{C_GOLD_BRIGHT}" stroke-opacity="0.7"/>
    <text x="196" y="16" text-anchor="middle" class="mono" font-size="9" fill="{C_MUTED}">UNIQUE STARS</text>
    <text x="196" y="35" text-anchor="middle" class="mono" font-size="15.5" font-weight="700" fill="{C_GOLD_BRIGHT}">{total_stars/1000:.1f}K★</text>

    <rect x="270" y="0" width="148" height="44" rx="5" fill="#0b0f18" stroke="{C_GREEN_BRIGHT}" stroke-opacity="0.7"/>
    <text x="344" y="16" text-anchor="middle" class="mono" font-size="9" fill="{C_MUTED}">DIFF ({total_files} FILES)</text>
    <text x="344" y="35" text-anchor="middle" class="mono" font-size="13.5" font-weight="700" fill="{C_GREEN_BRIGHT}">+{total_add:,} <tspan fill="{C_CRIMSON}">-{total_del}</tspan></text>
  </g>
""",
    ]

    accents = [C_PURPLE_BRIGHT, C_GOLD_BRIGHT, C_ICE, C_GREEN_BRIGHT]
    for i, item in enumerate(items):
        col_idx = i % cols
        row_idx = i // cols
        cx = start_x + col_idx * (card_w + gap_x)
        cy = start_y + row_idx * (card_h + gap_y)
        accent = accents[i % len(accents)]
        date_str = item["merged_at"][:10]
        wrap_w = 64 if cols == 2 else 42
        wrapped = textwrap.wrap(item["title"], width=wrap_w)[:2]
        line1 = escape(wrapped[0]) if wrapped else ""
        line2 = escape(wrapped[1]) if len(wrapped) > 1 else ""
        repo_short = item["repo"]
        pipe_d = f"M {cx+18:.1f} {cy+card_h-22:.1f} L {cx+card_w-18:.1f} {cy+card_h-22:.1f}"
        dur = 2.0 + i * 0.35

        parts.append(f'<a href="{escape(item["url"])}" target="_blank" rel="noopener noreferrer" class="card-link">')
        parts.append(f'<title>{escape(repo_short)}#{item["number"]} — {escape(item["title"])}</title>')
        parts.append(f"""
  <g id="oss-pr-{item['repo'].replace('/', '-')}-{item['number']}">
    <rect class="oss-shell" x="{cx:.1f}" y="{cy:.1f}" width="{card_w:.1f}" height="{card_h}" rx="7" fill="{C_CARD}" stroke="{accent}" stroke-opacity="0.62" stroke-width="1.5"/>
    <rect x="{cx:.1f}" y="{cy:.1f}" width="5" height="{card_h}" rx="2" fill="{C_PURPLE_BRIGHT}"/>

    <!-- Top Row: MERGED pill + Date -->
    <rect x="{cx+18:.1f}" y="{cy+16}" width="78" height="22" rx="4" fill="#231738" stroke="{C_PURPLE_BRIGHT}" stroke-opacity="0.85" stroke-width="1.1"/>
    <circle cx="{cx+30:.1f}" cy="{cy+27}" r="3.5" fill="{C_PURPLE_BRIGHT}" class="pulse-m" filter="url(#oss-glow)"/>
    <text x="{cx+40:.1f}" y="{cy+31}" class="mono" font-size="9.5" font-weight="700" fill="{C_PURPLE_BRIGHT}">MERGED</text>
    <text x="{cx+108:.1f}" y="{cy+31}" class="mono" font-size="11" fill="{C_GOLD_BRIGHT}" font-weight="700">PR #{item['number']}</text>
    <text x="{cx+card_w-18:.1f}" y="{cy+31}" text-anchor="end" class="mono" font-size="10.5" fill="{C_MUTED}">{date_str}</text>

    <!-- Repo & Stars -->
    <text x="{cx+18:.1f}" y="{cy+60}" class="mono" font-size="15.5" font-weight="700" fill="{C_WHITE}">{escape(repo_short)}</text>
    <text x="{cx+18:.1f}" y="{cy+79}" class="mono" font-size="11" fill="{accent}">{escape(item['language'])} • {fmt_stars(item['stars'])} • {item['commits']} commit{'s' if item['commits'] != 1 else ''}</text>

    <!-- PR Title -->
    <text x="{cx+18:.1f}" y="{cy+106}" class="sans" font-size="13" font-weight="600" fill="{C_WHITE}">{line1}</text>
    <text x="{cx+18:.1f}" y="{cy+124}" class="sans" font-size="13" font-weight="600" fill="{C_WHITE}">{line2}</text>

    <!-- Diff Stats -->
    <text x="{cx+18:.1f}" y="{cy+148}" class="mono" font-size="11.5" font-weight="700" fill="{C_GREEN_BRIGHT}">+{item['additions']:,}</text>
    <text x="{cx+76:.1f}" y="{cy+148}" class="mono" font-size="11.5" font-weight="700" fill="{C_CRIMSON}">-{item['deletions']}</text>
    <text x="{cx+118:.1f}" y="{cy+148}" class="mono" font-size="10.5" fill="{C_MUTED}">• {item['changed_files']} files changed</text>
    <text x="{cx+card_w-18:.1f}" y="{cy+148}" text-anchor="end" class="mono" font-size="10.5" font-weight="700" fill="{accent}">VIEW PR ↗</text>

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
</a>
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
