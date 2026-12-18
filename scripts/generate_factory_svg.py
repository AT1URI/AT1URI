#!/usr/bin/env python3
"""Generate the Living Factory animated SVG (GitHub README compatible: pure SVG + CSS + SMIL)."""

import hashlib
import json
import math
from pathlib import Path
from xml.sax.saxutils import escape

WIDTH = 1800
HEIGHT = 1200

# Color tokens (Deep Obsidian, Graphite/Charcoal, Antique Gold/Amber, Crimson/Burgundy, Cool White, Restrained Green)
C_BG = "#06080c"
C_PANEL = "#0c1017"
C_UNIT_BG = "#111722"
C_UNIT_BORDER = "#243042"
C_GRID_MINOR = "#0d131c"
C_GRID_MAJOR = "#141d2b"
C_GOLD = "#d4a843"
C_AMBER = "#b87333"
C_GOLD_DIM = "#5c481d"
C_WHITE = "#e6edf3"
C_MUTED = "#8b949e"
C_GREEN = "#3fb950"
C_CRIMSON = "#d94848"
C_BURGUNDY = "#7d1f28"
C_WARN = "#d29922"
C_SLATE = "#484f58"


def seeded_float(seed_str: str, lo: float, hi: float) -> float:
    h = hashlib.sha256(seed_str.encode("utf-8")).hexdigest()
    val = int(h[:8], 16) / 0xFFFFFFFF
    return lo + val * (hi - lo)


def ci_color(ci_state: str) -> str:
    return {
        "passing": C_GREEN,
        "failing": C_CRIMSON,
        "warning": C_WARN,
        "running": C_GOLD,
        "configured_no_runs": C_MUTED,
        "none": C_SLATE,
    }.get(ci_state, C_SLATE)


def ci_label(ci_state: str, wf_count: int) -> str:
    if ci_state == "passing":
        return f"CI:PASS ({wf_count})"
    if ci_state == "failing":
        return f"CI:FAIL ({wf_count})"
    if ci_state == "warning":
        return f"CI:WARN ({wf_count})"
    if ci_state == "running":
        return f"CI:RUN ({wf_count})"
    if ci_state == "configured_no_runs":
        return f"CI:IDLE ({wf_count})"
    return "NO-CI"


def compute_unit_positions(units: list) -> dict:
    """Deterministic coordinates for all 32 units across 3 division floors."""
    pos = {}

    # Division A: Left Floor (x: 34..514, y: 148..990) -> 2 cols x 4 rows
    div_a = [u for u in units if u["division"] == "A"]
    a_cols = [46, 286]
    a_rows = [165, 375, 585, 795]
    for idx, u in enumerate(div_a):
        col = idx % 2
        row = idx // 2
        jitter_y = 18 if col == 1 else 0
        pos[u["name"]] = {
            "x": a_cols[col],
            "y": a_rows[row] + jitter_y,
            "w": 212,
            "h": 116,
            "cx": a_cols[col] + 106,
            "cy": a_rows[row] + jitter_y + 58,
        }

    # Division B: Center Floor (x: 560..1240, y: 148..990) -> 14 units in staggered 3-2-3-3-3 mesh
    div_b = [u for u in units if u["division"] == "B"]
    b_coords = [
        # Row 0 (3)
        (572, 162), (796, 152), (1020, 162),
        # Row 1 (2 flanking central hub)
        (572, 336), (1020, 336),
        # Row 2 (3)
        (572, 510), (796, 495), (1020, 510),
        # Row 3 (3)
        (572, 684), (796, 672), (1020, 684),
        # Row 4 (3)
        (572, 858), (796, 848), (1020, 858),
    ]
    for idx, u in enumerate(div_b):
        bx, by = b_coords[idx]
        pos[u["name"]] = {
            "x": bx,
            "y": by,
            "w": 206,
            "h": 112,
            "cx": bx + 103,
            "cy": by + 56,
        }

    # Division C: Right Floor (x: 1280..1766, y: 148..990) -> 2 cols x 5 rows (10 units)
    div_c = [u for u in units if u["division"] == "C"]
    c_cols = [1292, 1534]
    c_rows = [165, 338, 511, 684, 857]
    for idx, u in enumerate(div_c):
        col = idx % 2
        row = idx // 2
        jitter_y = 14 if col == 0 else 0
        pos[u["name"]] = {
            "x": c_cols[col],
            "y": c_rows[row] + jitter_y,
            "w": 212,
            "h": 110,
            "cx": c_cols[col] + 106,
            "cy": c_rows[row] + jitter_y + 55,
        }

    return pos


def make_curved_conduit(x1: float, y1: float, x2: float, y2: float, style: str = "bezier") -> str:
    dx = x2 - x1
    dy = y2 - y1
    if style == "ortho":
        mx = x1 + dx * 0.5
        return f"M {x1:.1f} {y1:.1f} L {mx:.1f} {y1:.1f} L {mx:.1f} {y2:.1f} L {x2:.1f} {y2:.1f}"
    if style == "chamfer":
        mx = x1 + dx * 0.45
        c = 14 if abs(dy) > 28 else abs(dy) * 0.4
        sy = 1 if dy >= 0 else -1
        return (
            f"M {x1:.1f} {y1:.1f} L {mx - 10:.1f} {y1:.1f} "
            f"L {mx:.1f} {y1 + sy * c:.1f} L {mx:.1f} {y2 - sy * c:.1f} "
            f"L {mx + 10:.1f} {y2:.1f} L {x2:.1f} {y2:.1f}"
        )
    # Smooth industrial S-curve
    cx1 = x1 + dx * 0.42
    cy1 = y1 + dy * 0.12
    cx2 = x2 - dx * 0.42
    cy2 = y2 - dy * 0.12
    return f"M {x1:.1f} {y1:.1f} C {cx1:.1f} {cy1:.1f}, {cx2:.1f} {cy2:.1f}, {x2:.1f} {y2:.1f}"


def render_particle(path_d: str, dur: float, begin: float, color: str, radius: float = 2.4, shape: str = "circle") -> str:
    if shape == "rect":
        s = radius * 1.8
        return (
            f'<rect x="{-s/2:.1f}" y="{-s/2:.1f}" width="{s:.1f}" height="{s:.1f}" rx="1" fill="{color}" opacity="0.92">'
            f'<animateMotion dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite" path="{path_d}" rotate="auto"/>'
            f"</rect>"
        )
    return (
        f'<circle r="{radius:.1f}" fill="{color}" opacity="0.92">'
        f'<animateMotion dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite" path="{path_d}"/>'
        f"</circle>"
    )


def generate_svg(data: dict) -> str:
    units = data["units"]
    summary = data["summary"]
    arch_links = data["architectural_links"]
    pos = compute_unit_positions(units)

    parts = []
    parts.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" '
        f'width="100%" height="100%" role="img" aria-label="AT1URI Living Engineering Factory">'
    )

    # Defs: gradients, glow filters, grid pattern
    parts.append(f"""
  <defs>
    <pattern id="grid-minor" width="30" height="30" patternUnits="userSpaceOnUse">
      <path d="M 30 0 L 0 0 0 30" fill="none" stroke="{C_GRID_MINOR}" stroke-width="0.75"/>
    </pattern>
    <pattern id="grid-major" width="120" height="120" patternUnits="userSpaceOnUse">
      <rect width="120" height="120" fill="url(#grid-minor)"/>
      <path d="M 120 0 L 0 0 0 120" fill="none" stroke="{C_GRID_MAJOR}" stroke-width="1"/>
    </pattern>
    <radialGradient id="bg-vignette" cx="50%" cy="48%" r="70%">
      <stop offset="0%" stop-color="#0d131d" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="{C_BG}" stop-opacity="1"/>
    </radialGradient>
    <linearGradient id="header-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#111722"/>
      <stop offset="50%" stop-color="#161f2e"/>
      <stop offset="100%" stop-color="#111722"/>
    </linearGradient>
    <filter id="glow-gold" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="2.5" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="glow-soft" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="1.6" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <style>
    .mono {{ font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace; }}
    .sans {{ font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }}
    .flow-fast {{ stroke-dasharray: 6 10; animation: flowDash 1.8s linear infinite; }}
    .flow-med {{ stroke-dasharray: 8 14; animation: flowDash 3.2s linear infinite; }}
    .flow-slow {{ stroke-dasharray: 10 18; animation: flowDash 5.0s linear infinite; }}
    .flow-rev {{ stroke-dasharray: 5 11; animation: flowDashRev 2.6s linear infinite; }}
    .pulse-ok {{ animation: pulseOk 2.8s ease-in-out infinite; }}
    .pulse-fail {{ animation: pulseFail 1.3s ease-in-out infinite; }}
    .pulse-warn {{ animation: pulseWarn 2.1s ease-in-out infinite; }}
    .hub-spin {{ transform-origin: 900px 392px; animation: spinSlow 24s linear infinite; }}
    .hub-spin-rev {{ transform-origin: 900px 392px; animation: spinRev 16s linear infinite; }}
    @keyframes flowDash {{ to {{ stroke-dashoffset: -64; }} }}
    @keyframes flowDashRev {{ to {{ stroke-dashoffset: 64; }} }}
    @keyframes pulseOk {{ 0%, 100% {{ opacity: 0.55; }} 50% {{ opacity: 1; }} }}
    @keyframes pulseFail {{ 0%, 100% {{ opacity: 0.35; }} 50% {{ opacity: 1; }} }}
    @keyframes pulseWarn {{ 0%, 100% {{ opacity: 0.45; }} 50% {{ opacity: 0.95; }} }}
    @keyframes spinSlow {{ to {{ transform: rotate(360deg); }} }}
    @keyframes spinRev {{ to {{ transform: rotate(-360deg); }} }}
    @media (prefers-reduced-motion: reduce) {{
      .flow-fast, .flow-med, .flow-slow, .flow-rev, .pulse-ok, .pulse-fail, .pulse-warn, .hub-spin, .hub-spin-rev {{
        animation: none !important;
      }}
    }}
  </style>
""")

    # Background + Grid
    parts.append(f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{C_BG}"/>')
    parts.append(f'<rect width="{WIDTH}" height="{HEIGHT}" fill="url(#bg-vignette)"/>')
    parts.append(f'<rect width="{WIDTH}" height="{HEIGHT}" fill="url(#grid-major)" opacity="0.85"/>')

    # Layer 0: Division Floor Enclosures
    floors = [
        (24, 94, 514, 944, "DIVISION A // INFRASTRUCTURE FOUNDRY", "K8S • IAC • CLOUD CONTROL PLANES [8 UNITS]", C_AMBER),
        (554, 94, 692, 944, "DIVISION B // INTELLIGENCE LABORATORY", "EVALS • AGENTS • RAG • MCP GOVERNANCE [14 UNITS]", C_GOLD),
        (1262, 94, 514, 944, "DIVISION C // SYSTEMS RESEARCH LAB", "BENCHMARKS • GEOSPATIAL • COMPUTER VISION [10 UNITS]", C_WHITE),
    ]
    for fx, fy, fw, fh, title, sub, accent in floors:
        parts.append(
            f'<g id="floor-{title[9]}">'
            f'<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" rx="6" fill="{C_PANEL}" fill-opacity="0.72" stroke="#1b2432" stroke-width="1.2"/>'
            f'<path d="M {fx} {fy+24} L {fx+18} {fy} L {fx+fw-18} {fy} L {fx+fw} {fy+24}" fill="none" stroke="{accent}" stroke-opacity="0.35" stroke-width="1"/>'
            f'<text x="{fx+16}" y="{fy+22}" class="mono" font-size="11.5" font-weight="700" fill="{accent}" letter-spacing="1.4">{title}</text>'
            f'<text x="{fx+16}" y="{fy+38}" class="mono" font-size="9.5" fill="{C_MUTED}" letter-spacing="0.8">{sub}</text>'
            f'<line x1="{fx+14}" y1="{fy+46}" x2="{fx+fw-14}" y2="{fy+46}" stroke="#1c2533" stroke-width="1"/>'
            f'</g>'
        )

    # Central Hub inside Division B (between row 0 and row 2, at x=900, y=392)
    parts.append(f"""
  <g id="mcp-eval-hub">
    <circle cx="900" cy="392" r="56" fill="#0d131d" stroke="{C_GOLD_DIM}" stroke-width="1.2"/>
    <circle cx="900" cy="392" r="44" fill="none" stroke="{C_GOLD}" stroke-width="1" stroke-dasharray="6 6" class="hub-spin" opacity="0.7"/>
    <circle cx="900" cy="392" r="32" fill="none" stroke="{C_AMBER}" stroke-width="1.2" stroke-dasharray="4 8" class="hub-spin-rev" opacity="0.8"/>
    <circle cx="900" cy="392" r="16" fill="#161f2e" stroke="{C_GOLD}" stroke-width="1.2"/>
    <text x="900" y="389" text-anchor="middle" class="mono" font-size="8.5" font-weight="700" fill="{C_GOLD}">MCP / EVAL</text>
    <text x="900" y="400" text-anchor="middle" class="mono" font-size="7.5" fill="{C_WHITE}">ROUTER</text>
  </g>
""")

    # Layer 1: Ambient Industrial Network Fabric (dense background routing & trunk buses)
    parts.append('<g id="layer-ambient-network">')
    # Vertical division busbars
    busbars = [
        (274, 152, 274, 1020, C_AMBER, "flow-slow"),
        (784, 152, 784, 1020, C_GOLD, "flow-med"),
        (1008, 152, 1008, 1020, C_GOLD, "flow-rev"),
        (1522, 152, 1522, 1020, C_WHITE, "flow-fast"),
    ]
    for bx1, by1, bx2, by2, col, cls in busbars:
        parts.append(f'<line x1="{bx1}" y1="{by1}" x2="{bx2}" y2="{by2}" stroke="#1a2230" stroke-width="2.5"/>')
        parts.append(f'<line x1="{bx1}" y1="{by1}" x2="{bx2}" y2="{by2}" stroke="{col}" stroke-opacity="0.32" stroke-width="1.2" class="{cls}"/>')

    # Ambient intra-division and cross-floor conduits
    ambient_paths = []
    for u in units:
        p = pos[u["name"]]
        div = u["division"]
        # Connect each unit to its division busbar + downstream manifold
        if div == "A":
            bus_x = 274
            side_x = p["x"] + p["w"] if p["cx"] < bus_x else p["x"]
            d1 = make_curved_conduit(side_x, p["cy"], bus_x, p["cy"] + 14, "chamfer")
            ambient_paths.append((d1, C_AMBER, 0.32, "flow-med"))
        elif div == "B":
            hub_x, hub_y = 900, 392
            d1 = make_curved_conduit(p["cx"], p["cy"], hub_x, hub_y, "bezier")
            ambient_paths.append((d1, C_GOLD_DIM, 0.25, "flow-slow"))
        else:
            bus_x = 1522
            side_x = p["x"] + p["w"] if p["cx"] < bus_x else p["x"]
            d1 = make_curved_conduit(side_x, p["cy"], bus_x, p["cy"] - 10, "chamfer")
            ambient_paths.append((d1, C_MUTED, 0.28, "flow-fast"))

    for idx, (d, col, op, cls) in enumerate(ambient_paths):
        parts.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-opacity="{op}" stroke-width="1.1" class="{cls}"/>')
        if idx % 2 == 0:
            dur = seeded_float(f"amb-{idx}", 2.2, 5.4)
            beg = -seeded_float(f"amb-b-{idx}", 0.0, dur)
            parts.append(render_particle(d, dur, beg, col, 1.8))

    parts.append("</g>")

    # Layer 2: Verified Architectural Links (Cross-unit & Cross-division with multi-particles)
    parts.append('<g id="layer-architectural-links">')
    for idx, link in enumerate(arch_links):
        s_name, t_name = link["source"], link["target"]
        if s_name not in pos or t_name not in pos:
            continue
        sp, tp = pos[s_name], pos[t_name]
        sx = sp["x"] + sp["w"] if sp["cx"] < tp["cx"] else sp["x"]
        tx = tp["x"] if sp["cx"] < tp["cx"] else tp["x"] + tp["w"]
        if abs(sp["cx"] - tp["cx"]) < 40:
            sx, tx = sp["cx"], tp["cx"]
            sy = sp["y"] + sp["h"] if sp["cy"] < tp["cy"] else sp["y"]
            ty = tp["y"] if sp["cy"] < tp["cy"] else tp["y"] + tp["h"]
        else:
            sy, ty = sp["cy"], tp["cy"]

        d = make_curved_conduit(sx, sy, tx, ty, "bezier")
        parts.append(f'<path d="{d}" fill="none" stroke="{C_GOLD}" stroke-opacity="0.22" stroke-width="2.4"/>')
        parts.append(f'<path d="{d}" fill="none" stroke="{C_GOLD}" stroke-opacity="0.65" stroke-width="1.1" class="flow-med"/>')

        # 2 concurrent particles at different speeds/phases on every verified architectural link
        dur1 = seeded_float(f"link1-{s_name}-{t_name}", 2.0, 4.4)
        dur2 = dur1 * 1.45
        beg1 = -seeded_float(f"b1-{idx}", 0.0, dur1)
        beg2 = -seeded_float(f"b2-{idx}", 0.0, dur2)
        parts.append(render_particle(d, dur1, beg1, C_GOLD, 2.6))
        parts.append(render_particle(d, dur2, beg2, C_WHITE, 1.9, "rect"))

    parts.append("</g>")

    # Layer 3: Bottom Output Network & Collector Manifolds (y: 1052..1182)
    parts.append('<g id="layer-bottom-network">')
    parts.append(
        f'<rect x="24" y="1050" width="1752" height="126" rx="6" fill="{C_PANEL}" fill-opacity="0.88" stroke="#1d2736" stroke-width="1.2"/>'
        f'<text x="40" y="1070" class="mono" font-size="10.5" font-weight="700" fill="{C_GOLD}" letter-spacing="1.2">OUTPUT TELEMETRY &amp; ARTIFACT CONVERGENCE BUS</text>'
    )
    manifolds = [
        (180, 1118, "K8S / IAC RECONCILIATION BUS", C_AMBER),
        (640, 1118, "LLM EVAL &amp; ATTESTATION MANIFOLD", C_GOLD),
        (1140, 1118, "MCP GOVERNANCE &amp; AGENT STREAM", C_WHITE),
        (1580, 1118, "HIGH-THROUGHPUT &amp; CV TELEMETRY", C_GREEN),
    ]
    for mx, my, mlabel, mcol in manifolds:
        parts.append(
            f'<rect x="{mx-130}" y="{my-20}" width="260" height="40" rx="4" fill="#0d131d" stroke="{mcol}" stroke-opacity="0.55" stroke-width="1.1"/>'
            f'<text x="{mx}" y="{my+4}" text-anchor="middle" class="mono" font-size="9.5" font-weight="700" fill="{mcol}">{mlabel}</text>'
        )

    # Trunk streams from floors down to manifolds + horizontal collector bus
    trunk_paths = [
        (274, 1020, 180, 1098, C_AMBER, 2.3),
        (274, 1020, 640, 1098, C_AMBER, 3.4),
        (784, 1020, 640, 1098, C_GOLD, 2.1),
        (1008, 1020, 1140, 1098, C_GOLD, 2.5),
        (1522, 1020, 1580, 1098, C_WHITE, 1.9),
        (1522, 1020, 1140, 1098, C_GREEN, 3.1),
        (310, 1118, 510, 1118, C_GOLD, 1.8),
        (770, 1118, 1010, 1118, C_GOLD, 2.2),
        (1270, 1118, 1450, 1118, C_WHITE, 1.7),
    ]
    for i, (x1, y1, x2, y2, col, dur) in enumerate(trunk_paths):
        d = make_curved_conduit(x1, y1, x2, y2, "bezier")
        parts.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-opacity="0.45" stroke-width="1.5" class="flow-fast"/>')
        parts.append(render_particle(d, dur, -i * 0.4, col, 2.7))
        parts.append(render_particle(d, dur * 1.6, -i * 0.7, C_WHITE, 1.8))

    parts.append("</g>")

    # Layer 4: All 32 Project Production Units (each with independent internal pipeline & real CI state)
    parts.append('<g id="layer-production-units">')
    for u in units:
        name = u["name"]
        p = pos[name]
        x, y, w, h = p["x"], p["y"], p["w"], p["h"]
        ci = u["ci_state"]
        scol = ci_color(ci)
        pulse_cls = "pulse-fail" if ci == "failing" else ("pulse-warn" if ci == "warning" else "pulse-ok")
        div_accent = C_AMBER if u["division"] == "A" else (C_GOLD if u["division"] == "B" else C_WHITE)

        # Independent internal pipeline path inside each unit
        pipe_y = y + h - 20
        pipe_d = f"M {x+14:.1f} {pipe_y:.1f} L {x+w*0.35:.1f} {pipe_y:.1f} L {x+w*0.48:.1f} {pipe_y-8:.1f} L {x+w*0.72:.1f} {pipe_y-8:.1f} L {x+w*0.82:.1f} {pipe_y:.1f} L {x+w-14:.1f} {pipe_y:.1f}"
        dur = seeded_float(f"unit-{name}", 1.7, 6.2)
        beg1 = -seeded_float(f"ub1-{name}", 0.0, dur)
        beg2 = -seeded_float(f"ub2-{name}", 0.0, dur)

        disp_name = name if len(name) <= 23 else name[:21] + ".."
        role_txt = escape(u["role"][:28])
        lang_txt = escape(u["language"])
        ci_txt = ci_label(ci, u["workflow_count"])
        rel_txt = f" • {u['latest_release']}" if u.get("latest_release") else ""
        stars_txt = f"★{u['stars']}" if u["stars"] > 0 else ""

        parts.append(f'<g id="unit-{escape(name)}">')
        # Card shell with chamfered corner accent
        parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{C_UNIT_BG}" stroke="{C_UNIT_BORDER}" stroke-width="1.2"/>'
            f'<rect x="{x}" y="{y}" width="3.5" height="{h}" rx="1.5" fill="{scol}" opacity="0.88"/>'
        )
        # Failing warning halo
        if ci == "failing":
            parts.append(
                f'<rect x="{x-1}" y="{y-1}" width="{w+2}" height="{h+2}" rx="6" fill="none" stroke="{C_CRIMSON}" stroke-width="1" class="pulse-fail"/>'
            )

        # Header: status LED + Project Name
        parts.append(
            f'<circle cx="{x+15}" cy="{y+18}" r="4.2" fill="{scol}" class="{pulse_cls}" filter="url(#glow-soft)"/>'
            f'<text x="{x+26}" y="{y+22}" class="mono" font-size="11.2" font-weight="700" fill="{C_WHITE}">{escape(disp_name)}</text>'
        )
        # Role & Tech line
        parts.append(
            f'<text x="{x+14}" y="{y+40}" class="sans" font-size="9.5" fill="{C_MUTED}">{role_txt}</text>'
            f'<text x="{x+14}" y="{y+56}" class="mono" font-size="8.8" fill="{div_accent}">{lang_txt}{escape(rel_txt)}</text>'
            f'<text x="{x+w-12}" y="{y+56}" text-anchor="end" class="mono" font-size="8.8" fill="{scol}">{ci_txt}</text>'
        )
        if stars_txt:
            parts.append(
                f'<text x="{x+w-12}" y="{y+40}" text-anchor="end" class="mono" font-size="8.5" fill="{C_GOLD}">{stars_txt}</text>'
            )

        # Independent internal micro-pipeline + 2 concurrent particles
        parts.append(
            f'<path d="{pipe_d}" fill="none" stroke="#1e293b" stroke-width="2.2"/>'
            f'<path d="{pipe_d}" fill="none" stroke="{div_accent}" stroke-opacity="0.48" stroke-width="1.1"/>'
            f'<circle cx="{x+14}" cy="{pipe_y}" r="2.2" fill="{div_accent}"/>'
            f'<circle cx="{x+w-14}" cy="{pipe_y}" r="2.2" fill="{scol}"/>'
        )
        parts.append(render_particle(pipe_d, dur, beg1, div_accent, 2.3))
        parts.append(render_particle(pipe_d, dur * 1.35, beg2, scol, 1.8, "rect"))
        parts.append("</g>")

    parts.append("</g>")

    # Layer 5: Top Industrial Monitoring Strip (y: 12..78)
    ci_c = summary["ci_counts"]
    parts.append(f"""
  <g id="layer-top-monitoring-strip">
    <rect x="24" y="14" width="1752" height="64" rx="6" fill="url(#header-grad)" stroke="#243042" stroke-width="1.3"/>
    <circle cx="48" cy="46" r="6" fill="{C_GREEN}" class="pulse-ok" filter="url(#glow-gold)"/>
    <text x="66" y="40" class="mono" font-size="14" font-weight="700" fill="{C_WHITE}" letter-spacing="1.6">AT1URI // THE LIVING ENGINEERING FACTORY</text>
    <text x="66" y="58" class="mono" font-size="10" fill="{C_GOLD}" letter-spacing="0.9">32 AUTONOMOUS PRODUCTION UNITS • 3 ENGINEERING DIVISIONS • {summary['total_workflows']} GITHUB ACTIONS WORKFLOWS</text>

    <!-- Real CI Telemetry Counters -->
    <g transform="translate(960, 26)">
      <rect x="0" y="0" width="115" height="40" rx="4" fill="#0b1017" stroke="{C_GREEN}" stroke-opacity="0.5"/>
      <text x="57" y="16" text-anchor="middle" class="mono" font-size="8.5" fill="{C_MUTED}">CI PASSING</text>
      <text x="57" y="32" text-anchor="middle" class="mono" font-size="13" font-weight="700" fill="{C_GREEN}">{ci_c['passing']}</text>

      <rect x="125" y="0" width="115" height="40" rx="4" fill="#0b1017" stroke="{C_CRIMSON}" stroke-opacity="0.5"/>
      <text x="182" y="16" text-anchor="middle" class="mono" font-size="8.5" fill="{C_MUTED}">CI FAILING</text>
      <text x="182" y="32" text-anchor="middle" class="mono" font-size="13" font-weight="700" fill="{C_CRIMSON}">{ci_c['failing']}</text>

      <rect x="250" y="0" width="115" height="40" rx="4" fill="#0b1017" stroke="{C_WARN}" stroke-opacity="0.5"/>
      <text x="307" y="16" text-anchor="middle" class="mono" font-size="8.5" fill="{C_MUTED}">WARN / SKIP</text>
      <text x="307" y="32" text-anchor="middle" class="mono" font-size="13" font-weight="700" fill="{C_WARN}">{ci_c['warning']}</text>

      <rect x="375" y="0" width="115" height="40" rx="4" fill="#0b1017" stroke="{C_SLATE}" stroke-opacity="0.7"/>
      <text x="432" y="16" text-anchor="middle" class="mono" font-size="8.5" fill="{C_MUTED}">NO WORKFLOW</text>
      <text x="432" y="32" text-anchor="middle" class="mono" font-size="13" font-weight="700" fill="{C_WHITE}">{ci_c['none'] + ci_c['configured_no_runs']}</text>

      <rect x="500" y="0" width="296" height="40" rx="4" fill="#0b1017" stroke="{C_GOLD}" stroke-opacity="0.45"/>
      <text x="648" y="16" text-anchor="middle" class="mono" font-size="8.5" fill="{C_GOLD}">HONESTY CONTRACT</text>
      <text x="648" y="31" text-anchor="middle" class="mono" font-size="9" fill="{C_MUTED}">LEDS = REAL CI • PARTICLES = AMBIENT MOTION</text>
    </g>
  </g>
""")

    # Footer metadata line inside bottom panel
    parts.append(
        f'<text x="40" y="1164" class="mono" font-size="9" fill="{C_MUTED}">SOURCE: GITHUB API ({escape(data["owner"])}) • SNAPSHOT: {escape(data["generated_at"])} • SOLID GOLD CONDUIT = VERIFIED ARCHITECTURAL LINK • DASHED CONDUIT = AMBIENT FABRIC</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts)


def main():
    repo_root = Path(__file__).resolve().parent.parent
    data_path = repo_root / "assets" / "factory" / "factory-data.json"
    out_svg = repo_root / "assets" / "factory" / "factory.svg"
    data = json.loads(data_path.read_text(encoding="utf-8"))
    svg_text = generate_svg(data)
    out_svg.write_text(svg_text, encoding="utf-8")
    print(f"Generated {out_svg} ({len(svg_text):,} bytes)")


if __name__ == "__main__":
    main()
