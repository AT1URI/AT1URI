#!/usr/bin/env python3
"""Generate the AT1URI // CONVERGENCE animated SVG (GitHub README compatible: pure SVG + CSS + SMIL)."""

import hashlib
import json
from pathlib import Path
from xml.sax.saxutils import escape

WIDTH = 1200
HEIGHT = 1980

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
C_MUTED = "#9ba3ae"
C_GREEN = "#3fb950"
C_CRIMSON = "#d94848"
C_WARN = "#d29922"
C_SLATE = "#586069"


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
    """Deterministic 4-column coordinates across 3 stacked division floors (1200x1980)."""
    pos = {}
    cols = [42, 326, 610, 894]
    card_w = 264
    card_h = 128

    div_a = [u for u in units if u["division"] == "A"]
    for idx, u in enumerate(div_a):
        col = idx % 4
        row = idx // 4
        x = cols[col]
        y = 178 + row * 150 + (8 if col % 2 == 1 else 0)
        pos[u["name"]] = {"x": x, "y": y, "w": card_w, "h": card_h, "cx": x + card_w / 2, "cy": y + card_h / 2}

    div_b = [u for u in units if u["division"] == "B"]
    b_slots = [
        (0, 0), (1, 0), (2, 0), (3, 0),
        (0, 1),                 (3, 1),
        (0, 2), (1, 2), (2, 2), (3, 2),
        (0, 3), (1, 3), (2, 3), (3, 3),
    ]
    for idx, u in enumerate(div_b):
        col, row = b_slots[idx]
        x = cols[col]
        y = 582 + row * 150 + (8 if col % 2 == 1 else 0)
        pos[u["name"]] = {"x": x, "y": y, "w": card_w, "h": card_h, "cx": x + card_w / 2, "cy": y + card_h / 2}

    div_c = [u for u in units if u["division"] == "C"]
    c_slots = [
        (0, 0), (1, 0), (2, 0), (3, 0),
        (0, 1), (1, 1), (2, 1), (3, 1),
        (1, 2), (2, 2),
    ]
    for idx, u in enumerate(div_c):
        col, row = c_slots[idx]
        x = cols[col]
        y = 1286 + row * 150 + (8 if col % 2 == 1 else 0)
        pos[u["name"]] = {"x": x, "y": y, "w": card_w, "h": card_h, "cx": x + card_w / 2, "cy": y + card_h / 2}

    return pos


def make_curved_conduit(x1: float, y1: float, x2: float, y2: float, style: str = "bezier") -> str:
    dx = x2 - x1
    dy = y2 - y1
    if style == "chamfer":
        my = y1 + dy * 0.48
        c = 12 if abs(dx) > 24 else abs(dx) * 0.4
        sx = 1 if dx >= 0 else -1
        return (
            f"M {x1:.1f} {y1:.1f} L {x1:.1f} {my - 10:.1f} "
            f"L {x1 + sx * c:.1f} {my:.1f} L {x2 - sx * c:.1f} {my:.1f} "
            f"L {x2:.1f} {my + 10:.1f} L {x2:.1f} {y2:.1f}"
        )
    cx1 = x1 + dx * 0.38
    cy1 = y1 + dy * 0.15
    cx2 = x2 - dx * 0.38
    cy2 = y2 - dy * 0.15
    return f"M {x1:.1f} {y1:.1f} C {cx1:.1f} {cy1:.1f}, {cx2:.1f} {cy2:.1f}, {x2:.1f} {y2:.1f}"


def render_particle(path_d: str, dur: float, begin: float, color: str, radius: float = 2.8, shape: str = "circle") -> str:
    if shape == "rect":
        s = radius * 1.9
        return (
            f'<rect x="{-s/2:.1f}" y="{-s/2:.1f}" width="{s:.1f}" height="{s:.1f}" rx="1.2" fill="{color}" opacity="0.94">'
            f'<animateMotion dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite" path="{path_d}" rotate="auto"/>'
            f"</rect>"
        )
    return (
        f'<circle r="{radius:.1f}" fill="{color}" opacity="0.94">'
        f'<animateMotion dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite" path="{path_d}"/>'
        f"</circle>"
    )


def render_stage_nodes(x: float, y: float, w: float, h: float, ci_state: str, div_accent: str) -> str:
    """Render 4-stage workflow pipeline rail (SRC -> BLD -> TST -> OPS) inside each unit."""
    pipe_y = y + h - 22
    sx = x + 16
    ex = x + w - 16
    span = ex - sx
    pts = [
        (sx, pipe_y),
        (sx + span * 0.33, pipe_y - 7),
        (sx + span * 0.66, pipe_y - 7),
        (ex, pipe_y),
    ]
    labels = ["SRC", "BLD", "TST", "OPS"]

    if ci_state == "passing":
        cols = [div_accent, C_GOLD, C_GREEN, C_GREEN]
    elif ci_state == "failing":
        cols = [div_accent, C_GOLD, C_CRIMSON, C_SLATE]
    elif ci_state == "warning":
        cols = [div_accent, C_GOLD, C_WARN, C_SLATE]
    else:
        cols = [div_accent, C_SLATE, C_SLATE, C_SLATE]

    out = []
    for i, ((px, py), lbl, col) in enumerate(zip(pts, labels, cols)):
        pulse = ' class="pulse-fail"' if (ci_state == "failing" and i == 2) else (' class="pulse-ok"' if col == C_GREEN else "")
        out.append(
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.2" fill="#0b1017" stroke="{col}" stroke-width="1.4"{pulse}/>'
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="1.8" fill="{col}"/>'
            f'<text x="{px:.1f}" y="{py+11:.1f}" text-anchor="middle" class="mono" font-size="7" fill="{col}" opacity="0.9">{lbl}</text>'
        )
    return "\n".join(out)


def generate_svg(data: dict) -> str:
    units = data["units"]
    summary = data["summary"]
    arch_links = data["architectural_links"]
    pos = compute_unit_positions(units)

    parts = []
    parts.append(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" '
        f'width="100%" height="100%" role="img" aria-label="AT1URI CONVERGENCE">'
    )

    parts.append(f"""
  <defs>
    <pattern id="grid-minor" width="30" height="30" patternUnits="userSpaceOnUse">
      <path d="M 30 0 L 0 0 0 30" fill="none" stroke="{C_GRID_MINOR}" stroke-width="0.8"/>
    </pattern>
    <pattern id="grid-major" width="120" height="120" patternUnits="userSpaceOnUse">
      <rect width="120" height="120" fill="url(#grid-minor)"/>
      <path d="M 120 0 L 0 0 0 120" fill="none" stroke="{C_GRID_MAJOR}" stroke-width="1.1"/>
    </pattern>
    <radialGradient id="bg-vignette" cx="50%" cy="48%" r="72%">
      <stop offset="0%" stop-color="#0d131d" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="{C_BG}" stop-opacity="1"/>
    </radialGradient>
    <linearGradient id="header-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#111722"/>
      <stop offset="50%" stop-color="#161f2e"/>
      <stop offset="100%" stop-color="#111722"/>
    </linearGradient>
    <linearGradient id="sweep-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{C_GOLD}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{C_GOLD}" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="{C_GOLD}" stop-opacity="0"/>
    </linearGradient>
    <filter id="glow-gold" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="2.5" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="glow-soft" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="1.8" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <style>
    .mono {{ font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace; }}
    .sans {{ font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }}
    .flow-fast {{ stroke-dasharray: 7 11; animation: flowDash 1.7s linear infinite; }}
    .flow-med {{ stroke-dasharray: 9 15; animation: flowDash 3.0s linear infinite; }}
    .flow-slow {{ stroke-dasharray: 11 19; animation: flowDash 4.8s linear infinite; }}
    .flow-rev {{ stroke-dasharray: 6 12; animation: flowDashRev 2.5s linear infinite; }}
    .pulse-ok {{ animation: pulseOk 2.8s ease-in-out infinite; }}
    .pulse-fail {{ animation: pulseFail 1.2s ease-in-out infinite; }}
    .pulse-warn {{ animation: pulseWarn 2.0s ease-in-out infinite; }}
    .hub-spin {{ transform-origin: 600px 802px; animation: spinSlow 24s linear infinite; }}
    .hub-spin-rev {{ transform-origin: 600px 802px; animation: spinRev 16s linear infinite; }}
    @keyframes flowDash {{ to {{ stroke-dashoffset: -64; }} }}
    @keyframes flowDashRev {{ to {{ stroke-dashoffset: 64; }} }}
    @keyframes pulseOk {{ 0%, 100% {{ opacity: 0.6; }} 50% {{ opacity: 1; }} }}
    @keyframes pulseFail {{ 0%, 100% {{ opacity: 0.3; }} 50% {{ opacity: 1; }} }}
    @keyframes pulseWarn {{ 0%, 100% {{ opacity: 0.45; }} 50% {{ opacity: 0.98; }} }}
    @keyframes spinSlow {{ to {{ transform: rotate(360deg); }} }}
    @keyframes spinRev {{ to {{ transform: rotate(-360deg); }} }}
    @media (prefers-reduced-motion: reduce) {{
      .flow-fast, .flow-med, .flow-slow, .flow-rev, .pulse-ok, .pulse-fail, .pulse-warn, .hub-spin, .hub-spin-rev {{
        animation: none !important;
      }}
    }}
  </style>
""")

    parts.append(f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{C_BG}"/>')
    parts.append(f'<rect width="{WIDTH}" height="{HEIGHT}" fill="url(#bg-vignette)"/>')
    parts.append(f'<rect width="{WIDTH}" height="{HEIGHT}" fill="url(#grid-major)" opacity="0.88"/>')

    # Layer 0: Stacked Division Floors
    floors = [
        (22, 118, 1156, 378, "DIVISION A // INFRASTRUCTURE FOUNDRY", "CLOUD • KUBERNETES • IAC • CONTROL PLANES [8 UNITS]", C_AMBER),
        (22, 518, 1156, 682, "DIVISION B // INTELLIGENCE LABORATORY", "AI ENGINEERING • LLM EVALS • AGENTS • MCP GOVERNANCE [14 UNITS]", C_GOLD),
        (22, 1222, 1156, 540, "DIVISION C // SYSTEMS RESEARCH LABORATORY", "BENCHMARKING • GEOSPATIAL • COMPUTER VISION [10 UNITS]", C_WHITE),
    ]
    for fx, fy, fw, fh, title, sub, accent in floors:
        parts.append(
            f'<g id="floor-{title[9]}">'
            f'<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" rx="8" fill="{C_PANEL}" fill-opacity="0.78" stroke="#1d2736" stroke-width="1.4"/>'
            f'<path d="M {fx} {fy+24} L {fx+20} {fy} L {fx+fw-20} {fy} L {fx+fw} {fy+24}" fill="none" stroke="{accent}" stroke-opacity="0.45" stroke-width="1.3"/>'
            f'<text x="{fx+20}" y="{fy+28}" class="mono" font-size="14.5" font-weight="700" fill="{accent}" letter-spacing="1.4">{title}</text>'
            f'<text x="{fx+fw-20}" y="{fy+28}" text-anchor="end" class="mono" font-size="11.5" fill="{C_MUTED}" letter-spacing="0.8">{sub}</text>'
            f'<line x1="{fx+18}" y1="{fy+42}" x2="{fx+fw-18}" y2="{fy+42}" stroke="#1f2937" stroke-width="1.1"/>'
            f'</g>'
        )

    # Central MCP/Eval Router Hub inside Division B
    parts.append(f"""
  <g id="mcp-eval-hub">
    <circle cx="600" cy="802" r="78" fill="#0d131d" stroke="{C_GOLD_DIM}" stroke-width="1.6"/>
    <circle cx="600" cy="802" r="62" fill="none" stroke="{C_GOLD}" stroke-width="1.4" stroke-dasharray="8 7" class="hub-spin" opacity="0.78"/>
    <circle cx="600" cy="802" r="45" fill="none" stroke="{C_AMBER}" stroke-width="1.5" stroke-dasharray="5 9" class="hub-spin-rev" opacity="0.88"/>
    <circle cx="600" cy="802" r="25" fill="#161f2e" stroke="{C_GOLD}" stroke-width="1.5" filter="url(#glow-soft)"/>
    <text x="600" y="799" text-anchor="middle" class="mono" font-size="11" font-weight="700" fill="{C_GOLD}">MCP / EVAL</text>
    <text x="600" y="813" text-anchor="middle" class="mono" font-size="9.5" fill="{C_WHITE}">ROUTER</text>
  </g>
""")

    # Layer 1: Dense Dual-Rail Industrial Network Fabric + Chamfered Unit Drop-Legs
    parts.append('<g id="layer-ambient-network">')
    busbars = [
        (42, 312, 1158, 312, C_AMBER, "flow-slow"),
        (42, 322, 1158, 322, C_GOLD, "flow-fast"),
        (42, 716, 512, 716, C_GOLD, "flow-med"),
        (42, 726, 512, 726, C_WHITE, "flow-rev"),
        (688, 716, 1158, 716, C_GOLD, "flow-rev"),
        (688, 726, 1158, 726, C_AMBER, "flow-med"),
        (42, 1022, 1158, 1022, C_GOLD, "flow-med"),
        (42, 1420, 1158, 1420, C_WHITE, "flow-fast"),
        (42, 1430, 1158, 1430, C_GREEN, "flow-med"),
        (312, 154, 312, 1784, C_AMBER, "flow-slow"),
        (600, 154, 600, 1784, C_GOLD, "flow-fast"),
        (884, 154, 884, 1784, C_WHITE, "flow-med"),
    ]
    for bx1, by1, bx2, by2, col, cls in busbars:
        parts.append(f'<line x1="{bx1}" y1="{by1}" x2="{bx2}" y2="{by2}" stroke="#17202e" stroke-width="4.2"/>')
        parts.append(f'<line x1="{bx1}" y1="{by1}" x2="{bx2}" y2="{by2}" stroke="{col}" stroke-opacity="0.52" stroke-width="1.5" class="{cls}"/>')

    for sx, scol, sdur in [(312, C_AMBER, 5.5), (600, C_GOLD, 3.8), (884, C_WHITE, 4.6)]:
        sd = f"M {sx} 154 L {sx} 1784"
        parts.append(render_particle(sd, sdur, -0.5, scol, 2.8))
        parts.append(render_particle(sd, sdur * 1.4, -2.1, C_GREEN, 2.2, "rect"))

    for idx, u in enumerate(units):
        p = pos[u["name"]]
        div = u["division"]
        if div == "A":
            d_in = make_curved_conduit(p["cx"] - 36, 312, p["cx"] - 36, p["y"], "chamfer")
            d_out = make_curved_conduit(p["cx"] + 36, p["y"] + p["h"], p["cx"] + 36, 322, "chamfer")
            col, cls = C_AMBER, "flow-med"
        elif div == "B":
            d_in = make_curved_conduit(p["cx"], p["cy"], 600, 802, "bezier")
            d_out = make_curved_conduit(p["cx"] + 30, p["y"] + p["h"], p["cx"] + 30, 1022, "chamfer")
            col, cls = C_GOLD, "flow-slow"
        else:
            d_in = make_curved_conduit(p["cx"] - 36, 1420, p["cx"] - 36, p["y"], "chamfer")
            d_out = make_curved_conduit(p["cx"] + 36, p["y"] + p["h"], p["cx"] + 36, 1430, "chamfer")
            col, cls = C_WHITE, "flow-fast"

        parts.append(f'<path d="{d_in}" fill="none" stroke="#16202e" stroke-width="3.2"/>')
        parts.append(f'<path d="{d_in}" fill="none" stroke="{col}" stroke-opacity="0.48" stroke-width="1.3" class="{cls}"/>')
        parts.append(f'<path d="{d_out}" fill="none" stroke="{col}" stroke-opacity="0.35" stroke-width="1.1" class="flow-rev"/>')

        dur = seeded_float(f"amb-{idx}", 2.0, 4.8)
        beg = -seeded_float(f"amb-b-{idx}", 0.0, dur)
        parts.append(render_particle(d_in, dur, beg, col, 2.3))
        if idx % 2 == 0:
            parts.append(render_particle(d_out, dur * 1.25, beg * 0.7, C_GOLD, 1.9, "rect"))

    parts.append("</g>")

    # Layer 2: Multi-Lane Verified Architectural Pipelines & Junction Hubs
    parts.append('<g id="layer-architectural-links">')
    for idx, link in enumerate(arch_links):
        s_name, t_name = link["source"], link["target"]
        if s_name not in pos or t_name not in pos:
            continue
        sp, tp = pos[s_name], pos[t_name]
        sx = sp["cx"] + (18 if sp["cx"] < tp["cx"] else -18)
        sy = sp["cy"]
        tx = tp["cx"] - (18 if sp["cx"] < tp["cx"] else -18)
        ty = tp["cy"]
        d = make_curved_conduit(sx, sy, tx, ty, "bezier")
        parts.append(f'<path d="{d}" fill="none" stroke="#141c28" stroke-width="5.2"/>')
        parts.append(f'<path d="{d}" fill="none" stroke="{C_GOLD}" stroke-opacity="0.32" stroke-width="3.0"/>')
        parts.append(f'<path d="{d}" fill="none" stroke="{C_GOLD}" stroke-opacity="0.88" stroke-width="1.4" class="flow-fast"/>')

        dur1 = seeded_float(f"link1-{s_name}-{t_name}", 1.8, 3.9)
        dur2 = dur1 * 1.45
        dur3 = dur1 * 1.85
        beg1 = -seeded_float(f"b1-{idx}", 0.0, dur1)
        beg2 = -seeded_float(f"b2-{idx}", 0.0, dur2)
        beg3 = -seeded_float(f"b3-{idx}", 0.0, dur3)
        parts.append(render_particle(d, dur1, beg1, C_GOLD, 3.2))
        parts.append(render_particle(d, dur2, beg2, C_WHITE, 2.3, "rect"))
        parts.append(render_particle(d, dur3, beg3, C_GREEN, 2.0))

    junctions = [
        (312, 312, C_AMBER), (600, 312, C_GOLD), (884, 312, C_AMBER),
        (312, 716, C_GOLD), (884, 716, C_GOLD),
        (312, 1022, C_GOLD), (600, 1022, C_GOLD), (884, 1022, C_GOLD),
        (312, 1420, C_WHITE), (600, 1420, C_GREEN), (884, 1420, C_WHITE),
    ]
    for jx, jy, jcol in junctions:
        parts.append(
            f'<circle cx="{jx}" cy="{jy}" r="7" fill="#0b1017" stroke="{jcol}" stroke-width="1.8" filter="url(#glow-soft)"/>'
            f'<circle cx="{jx}" cy="{jy}" r="2.8" fill="{jcol}" class="pulse-ok"/>'
        )
    parts.append("</g>")

    # Layer 3: Bottom Output Network & Collector Manifolds (y: 1784..1956)
    parts.append('<g id="layer-bottom-network">')
    parts.append(
        f'<rect x="22" y="1784" width="1156" height="172" rx="8" fill="{C_PANEL}" fill-opacity="0.9" stroke="#1d2736" stroke-width="1.4"/>'
        f'<text x="42" y="1812" class="mono" font-size="13" font-weight="700" fill="{C_GOLD}" letter-spacing="1.2">OUTPUT TELEMETRY &amp; ARTIFACT CONVERGENCE BUS</text>'
    )
    manifolds = [
        (170, 1872, "K8S / IAC BUS", C_AMBER),
        (456, 1872, "EVAL MANIFOLD", C_GOLD),
        (744, 1872, "MCP GOVERNANCE", C_WHITE),
        (1030, 1872, "SYSTEMS &amp; CV STREAM", C_GREEN),
    ]
    for mx, my, mlabel, mcol in manifolds:
        parts.append(
            f'<rect x="{mx-122}" y="{my-26}" width="244" height="52" rx="5" fill="#0d131d" stroke="{mcol}" stroke-opacity="0.65" stroke-width="1.3"/>'
            f'<text x="{mx}" y="{my+5}" text-anchor="middle" class="mono" font-size="12" font-weight="700" fill="{mcol}">{mlabel}</text>'
        )

    trunk_paths = [
        (312, 1740, 170, 1846, C_AMBER, 2.1),
        (312, 1740, 456, 1846, C_GOLD, 2.7),
        (884, 1740, 744, 1846, C_WHITE, 2.0),
        (884, 1740, 1030, 1846, C_GREEN, 2.5),
        (292, 1872, 334, 1872, C_GOLD, 1.6),
        (578, 1872, 622, 1872, C_GOLD, 1.8),
        (866, 1872, 908, 1872, C_WHITE, 1.5),
    ]
    for i, (x1, y1, x2, y2, col, dur) in enumerate(trunk_paths):
        d = make_curved_conduit(x1, y1, x2, y2, "bezier")
        parts.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-opacity="0.52" stroke-width="1.8" class="flow-fast"/>')
        parts.append(render_particle(d, dur, -i * 0.4, col, 3.0))
        parts.append(render_particle(d, dur * 1.5, -i * 0.7, C_WHITE, 2.1, "rect"))

    parts.append(
        f'<text x="42" y="1936" class="mono" font-size="11" fill="{C_MUTED}">SOURCE: GITHUB API ({escape(data["owner"])}) • SNAPSHOT: {escape(data["generated_at"])} • SOLID GOLD = VERIFIED LINK • DASHED = AMBIENT FABRIC</text>'
    )
    parts.append("</g>")

    # Layer 4: All 32 Project Production Units with 4-Stage Workflow Rails
    parts.append('<g id="layer-production-units">')
    for u in units:
        name = u["name"]
        p = pos[name]
        x, y, w, h = p["x"], p["y"], p["w"], p["h"]
        ci = u["ci_state"]
        scol = ci_color(ci)
        pulse_cls = "pulse-fail" if ci == "failing" else ("pulse-warn" if ci == "warning" else "pulse-ok")
        div_accent = C_AMBER if u["division"] == "A" else (C_GOLD if u["division"] == "B" else C_WHITE)

        pipe_y = y + h - 22
        sx, ex = x + 16, x + w - 16
        span = ex - sx
        pipe_d = (
            f"M {sx:.1f} {pipe_y:.1f} L {sx + span*0.33:.1f} {pipe_y - 7:.1f} "
            f"L {sx + span*0.66:.1f} {pipe_y - 7:.1f} L {ex:.1f} {pipe_y:.1f}"
        )
        dur = seeded_float(f"unit-{name}", 1.6, 5.8)
        beg1 = -seeded_float(f"ub1-{name}", 0.0, dur)
        beg2 = -seeded_float(f"ub2-{name}", 0.0, dur)

        disp_name = name if len(name) <= 24 else name[:22] + ".."
        role_txt = escape(u["role"][:30])
        lang_txt = escape(u["language"])
        ci_txt = ci_label(ci, u["workflow_count"])
        rel_txt = f" • {u['latest_release']}" if u.get("latest_release") else ""
        stars_txt = f"★{u['stars']}" if u["stars"] > 0 else ""

        parts.append(f'<g id="unit-{escape(name)}">')
        parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{C_UNIT_BG}" stroke="{C_UNIT_BORDER}" stroke-width="1.4"/>'
            f'<rect x="{x}" y="{y}" width="4.5" height="{h}" rx="2" fill="{scol}" opacity="0.9"/>'
        )
        if ci == "failing":
            parts.append(
                f'<rect x="{x-1.5}" y="{y-1.5}" width="{w+3}" height="{h+3}" rx="7" fill="none" stroke="{C_CRIMSON}" stroke-width="1.2" class="pulse-fail"/>'
            )

        parts.append(
            f'<circle cx="{x+18}" cy="{y+22}" r="5" fill="{scol}" class="{pulse_cls}" filter="url(#glow-soft)"/>'
            f'<text x="{x+30}" y="{y+27}" class="mono" font-size="13.5" font-weight="700" fill="{C_WHITE}">{escape(disp_name)}</text>'
        )
        parts.append(
            f'<text x="{x+16}" y="{y+49}" class="sans" font-size="11.5" fill="{C_MUTED}">{role_txt}</text>'
            f'<text x="{x+16}" y="{y+70}" class="mono" font-size="11" font-weight="600" fill="{div_accent}">{lang_txt}{escape(rel_txt)}</text>'
            f'<text x="{x+w-14}" y="{y+70}" text-anchor="end" class="mono" font-size="11" font-weight="600" fill="{scol}">{ci_txt}</text>'
        )
        if stars_txt:
            parts.append(
                f'<text x="{x+w-14}" y="{y+49}" text-anchor="end" class="mono" font-size="10.5" fill="{C_GOLD}">{stars_txt}</text>'
            )

        parts.append(
            f'<path d="{pipe_d}" fill="none" stroke="#1e293b" stroke-width="2.6"/>'
            f'<path d="{pipe_d}" fill="none" stroke="{div_accent}" stroke-opacity="0.55" stroke-width="1.3"/>'
        )
        parts.append(render_particle(pipe_d, dur, beg1, div_accent, 2.7))
        parts.append(render_particle(pipe_d, dur * 1.35, beg2, scol, 2.1, "rect"))
        parts.append(render_stage_nodes(x, y, w, h, ci, div_accent))
        parts.append("</g>")

    parts.append("</g>")

    # Layer 5: Top Industrial Monitoring Strip (y: 16..100) with animated sweep
    ci_c = summary["ci_counts"]
    parts.append(f"""
  <g id="layer-top-monitoring-strip">
    <rect x="22" y="16" width="1156" height="84" rx="8" fill="url(#header-grad)" stroke="#243042" stroke-width="1.5"/>
    <rect x="22" y="16" width="180" height="2" fill="url(#sweep-grad)">
      <animate attributeName="x" values="22;998;22" dur="6.5s" repeatCount="indefinite"/>
    </rect>
    <circle cx="48" cy="46" r="7" fill="{C_GREEN}" class="pulse-ok" filter="url(#glow-gold)"/>
    <text x="66" y="46" class="mono" font-size="17" font-weight="700" fill="{C_WHITE}" letter-spacing="1.4">AT1URI // CONVERGENCE</text>
    <text x="66" y="68" class="mono" font-size="11.5" fill="{C_GOLD}" letter-spacing="0.7">32 AUTONOMOUS UNITS • 3 DIVISIONS • {summary['total_workflows']} GITHUB ACTIONS WORKFLOWS</text>
    <text x="66" y="86" class="mono" font-size="10.5" fill="{C_MUTED}">LEDS &amp; STAGES = REAL GITHUB CI • PARTICLES = SIMULATED AMBIENT MOTION</text>

    <g transform="translate(520, 30)" id="audio-play-btn" style="cursor:pointer;">
      <rect x="0" y="0" width="156" height="54" rx="5" fill="#0b1017" stroke="{C_GOLD}" stroke-opacity="0.72" stroke-width="1.3"/>
      <circle cx="27" cy="27" r="16" fill="#161f2e" stroke="{C_GOLD}" stroke-width="1.3" filter="url(#glow-soft)"/>
      <polygon points="23,19 23,35 35,27" fill="{C_GOLD}"/>
      <text x="52" y="21" class="mono" font-size="9.5" font-weight="700" fill="{C_GREEN}">● AUDIO</text>
      <text x="52" y="40" class="mono" font-size="13" font-weight="700" fill="{C_WHITE}">PLAY</text>
      <rect x="104" y="26" width="4" height="16" rx="1" fill="{C_GOLD}"><animate attributeName="height" values="6;20;9;18;6" dur="0.85s" repeatCount="indefinite"/><animate attributeName="y" values="36;22;33;24;36" dur="0.85s" repeatCount="indefinite"/></rect>
      <rect x="112" y="20" width="4" height="22" rx="1" fill="{C_WHITE}"><animate attributeName="height" values="18;7;22;10;18" dur="0.72s" repeatCount="indefinite"/><animate attributeName="y" values="24;35;20;32;24" dur="0.72s" repeatCount="indefinite"/></rect>
      <rect x="120" y="24" width="4" height="18" rx="1" fill="{C_GOLD}"><animate attributeName="height" values="8;22;12;19;8" dur="0.95s" repeatCount="indefinite"/><animate attributeName="y" values="34;20;30;23;34" dur="0.95s" repeatCount="indefinite"/></rect>
      <rect x="128" y="28" width="4" height="14" rx="1" fill="{C_AMBER}"><animate attributeName="height" values="14;6;19;8;14" dur="0.68s" repeatCount="indefinite"/><animate attributeName="y" values="28;36;23;34;28" dur="0.68s" repeatCount="indefinite"/></rect>
      <rect x="136" y="22" width="4" height="20" rx="1" fill="{C_GOLD}"><animate attributeName="height" values="7;19;11;21;7" dur="0.80s" repeatCount="indefinite"/><animate attributeName="y" values="35;23;31;21;35" dur="0.80s" repeatCount="indefinite"/></rect>
    </g>

    <g transform="translate(690, 30)">
      <rect x="0" y="0" width="110" height="54" rx="5" fill="#0b1017" stroke="{C_GREEN}" stroke-opacity="0.55"/>
      <text x="55" y="20" text-anchor="middle" class="mono" font-size="10" fill="{C_MUTED}">CI PASSING</text>
      <text x="55" y="43" text-anchor="middle" class="mono" font-size="18" font-weight="700" fill="{C_GREEN}">{ci_c['passing']}</text>

      <rect x="120" y="0" width="110" height="54" rx="5" fill="#0b1017" stroke="{C_CRIMSON}" stroke-opacity="0.55"/>
      <text x="175" y="20" text-anchor="middle" class="mono" font-size="10" fill="{C_MUTED}">CI FAILING</text>
      <text x="175" y="43" text-anchor="middle" class="mono" font-size="18" font-weight="700" fill="{C_CRIMSON}">{ci_c['failing']}</text>

      <rect x="240" y="0" width="110" height="54" rx="5" fill="#0b1017" stroke="{C_WARN}" stroke-opacity="0.55"/>
      <text x="295" y="20" text-anchor="middle" class="mono" font-size="10" fill="{C_MUTED}">WARN / SKIP</text>
      <text x="295" y="43" text-anchor="middle" class="mono" font-size="18" font-weight="700" fill="{C_WARN}">{ci_c['warning']}</text>

      <rect x="360" y="0" width="110" height="54" rx="5" fill="#0b1017" stroke="{C_SLATE}" stroke-opacity="0.75"/>
      <text x="415" y="20" text-anchor="middle" class="mono" font-size="10" fill="{C_MUTED}">NO WORKFLOW</text>
      <text x="415" y="43" text-anchor="middle" class="mono" font-size="18" font-weight="700" fill="{C_WHITE}">{ci_c['none'] + ci_c['configured_no_runs']}</text>
    </g>
  </g>
""")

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
