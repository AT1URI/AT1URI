#!/usr/bin/env python3
"""Generate the AT1URI // CONVERGENCE Audio Telemetry Strip SVG (GitHub README compatible)."""

import hashlib
from pathlib import Path


def seeded_float(seed_str: str, lo: float, hi: float) -> float:
    h = hashlib.sha256(seed_str.encode("utf-8")).hexdigest()
    val = int(h[:8], 16) / 0xFFFFFFFF
    return lo + val * (hi - lo)


def generate_audio_svg() -> str:
    W, H = 1200, 108
    bars = []
    num_bars = 28
    start_x = 760
    bar_w = 5
    gap = 4
    base_y = 76

    for i in range(num_bars):
        bx = start_x + i * (bar_w + gap)
        min_h = seeded_float(f"bmin-{i}", 6, 14)
        max_h = seeded_float(f"bmax-{i}", 26, 48)
        mid_h = (min_h + max_h) * 0.55
        dur = seeded_float(f"bdur-{i}", 0.55, 1.45)
        beg = -seeded_float(f"bbeg-{i}", 0.0, dur)
        col = "#d4a843" if i % 3 != 0 else ("#e6edf3" if i % 6 == 0 else "#b87333")
        bars.append(
            f'<rect x="{bx}" y="{base_y - mid_h:.1f}" width="{bar_w}" height="{mid_h:.1f}" rx="1.5" fill="{col}" opacity="0.88">\n'
            f'  <animate attributeName="height" values="{min_h:.1f};{max_h:.1f};{min_h*1.3:.1f};{max_h*0.85:.1f};{min_h:.1f}" dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>\n'
            f'  <animate attributeName="y" values="{base_y-min_h:.1f};{base_y-max_h:.1f};{base_y-min_h*1.3:.1f};{base_y-max_h*0.85:.1f};{base_y-min_h:.1f}" dur="{dur:.2f}s" begin="{beg:.2f}s" repeatCount="indefinite"/>\n'
            f'</rect>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="100%" height="100%" role="img" aria-label="Audio Telemetry: Wake Me Up (Single Version) - The Weeknd feat. Justice">
  <defs>
    <linearGradient id="aud-bg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0b0f17"/>
      <stop offset="50%" stop-color="#111722"/>
      <stop offset="100%" stop-color="#0b0f17"/>
    </linearGradient>
    <filter id="aud-glow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="2.5" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <style>
    .mono {{ font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace; }}
    .sans {{ font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }}
    .play-ring {{ animation: ringPulse 2.2s ease-in-out infinite; transform-origin: 62px 54px; }}
    @keyframes ringPulse {{ 0%, 100% {{ opacity: 0.45; transform: scale(1); }} 50% {{ opacity: 1; transform: scale(1.06); }} }}
    @media (prefers-reduced-motion: reduce) {{ .play-ring {{ animation: none !important; }} }}
  </style>

  <rect width="{W}" height="{H}" rx="8" fill="url(#aud-bg)" stroke="#243042" stroke-width="1.5"/>
  <rect x="0" y="0" width="5" height="{H}" rx="2" fill="#d4a843"/>

  <!-- Play Button -->
  <circle cx="62" cy="54" r="28" fill="#161f2e" stroke="#d4a843" stroke-width="1.8" class="play-ring" filter="url(#aud-glow)"/>
  <polygon points="55,41 55,67 76,54" fill="#d4a843"/>

  <!-- Track Metadata -->
  <text x="110" y="34" class="mono" font-size="11" font-weight="700" fill="#3fb950" letter-spacing="1.4">● AUDIO TELEMETRY // CLICK TO PLAY</text>
  <text x="110" y="61" class="mono" font-size="20" font-weight="700" fill="#e6edf3" letter-spacing="0.6">WAKE ME UP (SINGLE VERSION)</text>
  <text x="110" y="83" class="sans" font-size="13" fill="#d4a843" letter-spacing="0.5">THE WEEKND FEAT. JUSTICE • OFFICIAL AUDIO</text>

  <!-- Animated Equalizer Bars -->
  <g id="eq-bars">
    {chr(10).join(bars)}
  </g>

  <!-- Action Pill -->
  <rect x="1032" y="33" width="140" height="42" rx="5" fill="#161f2e" stroke="#d4a843" stroke-opacity="0.7" stroke-width="1.3"/>
  <text x="1102" y="59" text-anchor="middle" class="mono" font-size="12" font-weight="700" fill="#d4a843">▶ LISTEN NOW</text>
</svg>
"""


def main():
    root = Path(__file__).resolve().parent.parent
    out = root / "assets" / "factory" / "audio-module.svg"
    svg = generate_audio_svg()
    out.write_text(svg, encoding="utf-8")
    print(f"Generated {out} ({len(svg):,} bytes)")


if __name__ == "__main__":
    main()
