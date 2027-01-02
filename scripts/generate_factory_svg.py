#!/usr/bin/env python3
"""Generate the AT1URI // CONVERGENCE animated SVG (GitHub README compatible: pure SVG + CSS + SMIL)."""

import hashlib
import json
from pathlib import Path
from xml.sax.saxutils import escape

WIDTH = 1200
HEIGHT = 2748

# Color tokens (Deep Obsidian, Graphite/Charcoal, Glowing Antique Gold/Amber, Crimson, Cool White, Restrained Emerald, Subtle Telemetry Cyan)
C_BG = "#05070b"
C_PANEL = "#0b1018"
C_UNIT_BG = "#0f1622"
C_UNIT_BORDER = "#263449"
C_GRID_MINOR = "#0c121b"
C_GRID_MAJOR = "#152030"
C_GOLD = "#e0b34c"
C_GOLD_BRIGHT = "#f7d77d"
C_AMBER = "#c47d3b"
C_GOLD_DIM = "#69511f"
C_WHITE = "#edf2f7"
C_ICE = "#79c0ff"
C_MUTED = "#9ba6b5"
C_GREEN = "#3fb950"
C_GREEN_BRIGHT = "#56d364"
C_CRIMSON = "#f05252"
C_WARN = "#e3a008"
C_SLATE = "#586069"

HUB_X = 600
HUB_Y = 1406


def seeded_float(seed_str: str, lo: float, hi: float) -> float:
    h = hashlib.sha256(seed_str.encode("utf-8")).hexdigest()
    val = int(h[:8], 16) / 0xFFFFFFFF
    return lo + val * (hi - lo)


def ci_color(ci_state: str) -> str:
    return {
        "passing": C_GREEN,
        "failing": C_CRIMSON,
        "warning": C_WARN,
        "running": C_GOLD_BRIGHT,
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
    """Deterministic coordinates across 3 stacked division floors (1200x2748, 45 units)."""
    pos = {}
    cols = [42, 326, 610, 894]
    card_w = 264
    card_h = 128

    # Division A: Twin featured gateway/runtime pods + 12 units (4x3 grid) + twin featured Notary & CoDel pods
    feat_a_names = ("Declarative-Change-Verifier", "K8s-Outbox-Feed-Runtime", "X509-Notary", "Codel-Binpack")
    other_a = [u for u in units if u["division"] == "A" and u["name"] not in feat_a_names]
    for u in units:
        if u["name"] == "Declarative-Change-Verifier":
            pos[u["name"]] = {
                "x": 42, "y": 178, "w": 548, "h": 128, "cx": 316, "cy": 242,
                "featured": True, "featured_badge": "PRE-APPLY IAC GATE", "featured_color": C_GOLD_BRIGHT,
            }
        elif u["name"] == "K8s-Outbox-Feed-Runtime":
            pos[u["name"]] = {
                "x": 610, "y": 178, "w": 548, "h": 128, "cx": 884, "cy": 242,
                "featured": True, "featured_badge": "EKS OUTBOX RUNTIME", "featured_color": C_GREEN_BRIGHT,
            }
        elif u["name"] == "X509-Notary":
            pos[u["name"]] = {
                "x": 42, "y": 786, "w": 548, "h": 128, "cx": 316, "cy": 850,
                "featured": True, "featured_badge": "SPIFFE & MERKLE NOTARY", "featured_color": C_ICE,
            }
        elif u["name"] == "Codel-Binpack":
            pos[u["name"]] = {
                "x": 610, "y": 786, "w": 548, "h": 128, "cx": 884, "cy": 850,
                "featured": True, "featured_badge": "NEW // CODEL & SPOT BINPACK", "featured_color": C_GOLD_BRIGHT,
            }
    for idx, u in enumerate(other_a):
        col = idx % 4
        row = idx // 4
        x = cols[col]
        y = 334 + row * 150 + (8 if col % 2 == 1 else 0)
        pos[u["name"]] = {"x": x, "y": y, "w": card_w, "h": card_h, "cx": x + card_w / 2, "cy": y + card_h / 2}

    # Division B: Twin featured AI gateway/router pods + 14 units -> 4-2-4-4 grid around central MCP/Eval Hub
    feat_b_names = ("Llm-Gateway-Guardrails", "Paged-Affinity-Dispatch")
    other_b = [u for u in units if u["division"] == "B" and u["name"] not in feat_b_names]
    for u in units:
        if u["name"] == "Llm-Gateway-Guardrails":
            pos[u["name"]] = {
                "x": 42, "y": 1040, "w": 548, "h": 128, "cx": 316, "cy": 1104,
                "featured": True, "featured_badge": "ZERO-TRUST AI GATEWAY", "featured_color": C_GREEN_BRIGHT,
            }
        elif u["name"] == "Paged-Affinity-Dispatch":
            pos[u["name"]] = {
                "x": 610, "y": 1040, "w": 548, "h": 128, "cx": 884, "cy": 1104,
                "featured": True, "featured_badge": "PAGEDATTENTION ROUTER", "featured_color": C_ICE,
            }

    b_slots = [
        (0, 0), (1, 0), (2, 0), (3, 0),
        (0, 1),                 (3, 1),
        (0, 2), (1, 2), (2, 2), (3, 2),
        (0, 3), (1, 3), (2, 3), (3, 3),
    ]
    for idx, u in enumerate(other_b):
        col, row = b_slots[idx]
        x = cols[col]
        y = 1194 + row * 150 + (8 if col % 2 == 1 else 0)
        pos[u["name"]] = {"x": x, "y": y, "w": card_w, "h": card_h, "cx": x + card_w / 2, "cy": y + card_h / 2}

    # Division C: Twin featured SRE prober & Wasm sandbox pods + 11 units -> 4-4-3 symmetric grid
    feat_c_names = ("Blackbox-Burnrate-Monitor", "Idempotent-Sandbox")
    other_c = [u for u in units if u["division"] == "C" and u["name"] not in feat_c_names]
    for u in units:
        if u["name"] == "Blackbox-Burnrate-Monitor":
            pos[u["name"]] = {
                "x": 42, "y": 1894, "w": 548, "h": 128, "cx": 316, "cy": 1958,
                "featured": True, "featured_badge": "SRE BURNRATE PROBER", "featured_color": C_ICE,
            }
        elif u["name"] == "Idempotent-Sandbox":
            pos[u["name"]] = {
                "x": 610, "y": 1894, "w": 548, "h": 128, "cx": 884, "cy": 1958,
                "featured": True, "featured_badge": "WASM SANDBOX RUNTIME", "featured_color": C_GOLD_BRIGHT,
            }
    c_positions = [
        (cols[0], 2054), (cols[1], 2062), (cols[2], 2054), (cols[3], 2062),
        (cols[0], 2204), (cols[1], 2212), (cols[2], 2204), (cols[3], 2212),
        (184, 2354),     (468, 2362),     (752, 2354),
    ]
    for idx, u in enumerate(other_c):
        x, y = c_positions[idx]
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
    cy1 = y1 + dy * 0.16
    cx2 = x2 - dx * 0.38
    cy2 = y2 - dy * 0.16
    return f"M {x1:.1f} {y1:.1f} C {cx1:.1f} {cy1:.1f}, {cx2:.1f} {cy2:.1f}, {x2:.1f} {y2:.1f}"


def render_particle(path_d: str, dur: float, begin: float, color: str, radius: float = 2.8, shape: str = "circle", glow: bool = False) -> str:
    flt = ' filter="url(#glow-soft)"' if glow else ""
    if shape == "rect":
        s = radius * 1.9
        return (
            f'<rect x="{-s/2:.1f}" y="{-s/2:.1f}" width="{s:.1f}" height="{s:.1f}" rx="1.2" fill="{color}" opacity="0.96"{flt}>'
            f'<animateMotion dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite" path="{path_d}" rotate="auto"/>'
            f"</rect>"
        )
    return (
        f'<circle r="{radius:.1f}" fill="{color}" opacity="0.96"{flt}>'
        f'<animateMotion dur="{dur:.2f}s" begin="{begin:.2f}s" repeatCount="indefinite" path="{path_d}"/>'
        f"</circle>"
    )


def render_stage_nodes(x: float, y: float, w: float, h: float, ci_state: str, div_accent: str) -> str:
    """Render rigorous 5-stage CI/CD pipeline rail (SRC -> BLD -> SEC -> TST -> OPS) inside each unit."""
    pipe_y = y + h - 22
    sx = x + 18
    ex = x + w - 18
    span = ex - sx
    pts = [
        (sx, pipe_y),
        (sx + span * 0.25, pipe_y - 7),
        (sx + span * 0.50, pipe_y - 9),
        (sx + span * 0.75, pipe_y - 7),
        (ex, pipe_y),
    ]
    labels = ["SRC", "BLD", "SEC", "TST", "OPS"]

    if ci_state == "passing":
        cols = [div_accent, C_GOLD_BRIGHT, C_ICE, C_GREEN_BRIGHT, C_GREEN_BRIGHT]
    elif ci_state == "failing":
        cols = [div_accent, C_GOLD, C_WARN, C_CRIMSON, C_SLATE]
    elif ci_state == "warning":
        cols = [div_accent, C_GOLD, C_WARN, C_WARN, C_SLATE]
    else:
        cols = [div_accent, C_SLATE, C_SLATE, C_SLATE, C_SLATE]

    out = []
    for i, ((px, py), lbl, col) in enumerate(zip(pts, labels, cols)):
        pulse = ' class="pulse-fail"' if (ci_state == "failing" and i == 3) else (' class="pulse-ok"' if col in (C_GREEN_BRIGHT, C_ICE) else "")
        flt = ' filter="url(#glow-soft)"' if col in (C_GREEN_BRIGHT, C_CRIMSON, C_ICE, C_GOLD_BRIGHT) else ""
        out.append(
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.3" fill="#090e16" stroke="{col}" stroke-width="1.5"{pulse}{flt}/>'
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="1.9" fill="{col}"/>'
            f'<text x="{px:.1f}" y="{py+12:.1f}" text-anchor="middle" class="mono" font-size="6.9" font-weight="600" fill="{col}" opacity="0.95">{lbl}</text>'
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
    <radialGradient id="bg-vignette" cx="50%" cy="46%" r="72%">
      <stop offset="0%" stop-color="#101926" stop-opacity="0.72"/>
      <stop offset="100%" stop-color="{C_BG}" stop-opacity="1"/>
    </radialGradient>
    <radialGradient id="aura-hub" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{C_GOLD}" stop-opacity="0.24"/>
      <stop offset="55%" stop-color="{C_AMBER}" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="{C_GOLD}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="aura-gateway" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{C_GREEN}" stop-opacity="0.20"/>
      <stop offset="50%" stop-color="{C_GOLD}" stop-opacity="0.09"/>
      <stop offset="100%" stop-color="{C_GOLD}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="aura-bottom" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{C_ICE}" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="{C_BG}" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="header-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0d131d"/>
      <stop offset="50%" stop-color="#182334"/>
      <stop offset="100%" stop-color="#0d131d"/>
    </linearGradient>
    <linearGradient id="featured-grad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#111c29"/>
      <stop offset="50%" stop-color="#13222b"/>
      <stop offset="100%" stop-color="#181d29"/>
    </linearGradient>
    <linearGradient id="sweep-grad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{C_GOLD_BRIGHT}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{C_GOLD_BRIGHT}" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="{C_GOLD_BRIGHT}" stop-opacity="0"/>
    </linearGradient>
    <filter id="glow-gold" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="3.4" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="glow-soft" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="2.1" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="glow-line" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="2.6" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
  </defs>
  <style>
    .mono {{ font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace; }}
    .sans {{ font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }}
    .flow-fast {{ stroke-dasharray: 7 10; animation: flowDash 1.4s linear infinite; }}
    .flow-med {{ stroke-dasharray: 10 14; animation: flowDash 2.7s linear infinite; }}
    .flow-slow {{ stroke-dasharray: 12 18; animation: flowDash 4.4s linear infinite; }}
    .flow-rev {{ stroke-dasharray: 6 11; animation: flowDashRev 2.2s linear infinite; }}
    .pulse-ok {{ animation: pulseOk 2.4s ease-in-out infinite; }}
    .pulse-fail {{ animation: pulseFail 1.1s ease-in-out infinite; }}
    .pulse-warn {{ animation: pulseWarn 1.9s ease-in-out infinite; }}
    .hub-spin {{ transform-origin: {HUB_X}px {HUB_Y}px; animation: spinSlow 22s linear infinite; }}
    .hub-spin-rev {{ transform-origin: {HUB_X}px {HUB_Y}px; animation: spinRev 14s linear infinite; }}
    .unit-link {{ cursor: pointer; text-decoration: none; }}
    .unit-link:hover .unit-shell {{ stroke: {C_GOLD_BRIGHT}; stroke-width: 2.2; filter: url(#glow-soft); }}
    @keyframes flowDash {{ to {{ stroke-dashoffset: -64; }} }}
    @keyframes flowDashRev {{ to {{ stroke-dashoffset: 64; }} }}
    @keyframes pulseOk {{ 0%, 100% {{ opacity: 0.6; }} 50% {{ opacity: 1; }} }}
    @keyframes pulseFail {{ 0%, 100% {{ opacity: 0.25; }} 50% {{ opacity: 1; }} }}
    @keyframes pulseWarn {{ 0%, 100% {{ opacity: 0.45; }} 50% {{ opacity: 1; }} }}
    @keyframes spinSlow {{ to {{ transform: rotate(360deg); }} }}
    @keyframes spinRev {{ to {{ transform: rotate(-360deg); }} }}
    @media (prefers-reduced-motion: reduce) {{
      .flow-fast, .flow-med, .flow-slow, .flow-rev, .pulse-ok, .pulse-fail, .pulse-warn, .hub-spin, .hub-spin-rev {{
        animation: none !important;
      }}
    }}
  </style>
""")

    # Background + Ambient Spotlights
    parts.append(f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{C_BG}"/>')
    parts.append(f'<rect width="{WIDTH}" height="{HEIGHT}" fill="url(#bg-vignette)"/>')
    parts.append(f'<rect width="{WIDTH}" height="{HEIGHT}" fill="url(#grid-major)" opacity="0.9"/>')
    parts.append(f'<ellipse cx="600" cy="242" rx="460" ry="170" fill="url(#aura-hub)"/>')
    parts.append(f'<ellipse cx="600" cy="850" rx="420" ry="140" fill="url(#aura-bottom)"/>')
    parts.append(f'<ellipse cx="600" cy="1104" rx="460" ry="180" fill="url(#aura-gateway)"/>')
    parts.append(f'<circle cx="{HUB_X}" cy="{HUB_Y}" r="260" fill="url(#aura-hub)"/>')
    parts.append(f'<ellipse cx="600" cy="1958" rx="460" ry="165" fill="url(#aura-bottom)"/>')
    parts.append(f'<ellipse cx="600" cy="2633" rx="560" ry="130" fill="url(#aura-bottom)"/>')

    # Layer 0: Stacked Division Floors
    floors = [
        (22, 118, 1156, 840, "DIVISION A // INFRASTRUCTURE FOUNDRY", f"SPIFFE mTLS • PRE-APPLY GATES • K8S • IAC [{summary['divisions']['A']} UNITS]", C_AMBER),
        (22, 980, 1156, 832, "DIVISION B // INTELLIGENCE LABORATORY", f"ZERO-TRUST AI • LLM EVALS • AGENTS • MCP GOVERNANCE [{summary['divisions']['B']} UNITS]", C_GOLD_BRIGHT),
        (22, 1834, 1156, 696, "DIVISION C // SYSTEMS RESEARCH LABORATORY", f"SRE PROBERS • BENCHMARKING • GEOSPATIAL • CV [{summary['divisions']['C']} UNITS]", C_ICE),
    ]
    for fx, fy, fw, fh, title, sub, accent in floors:
        parts.append(
            f'<g id="floor-{title[9]}">'
            f'<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" rx="8" fill="{C_PANEL}" fill-opacity="0.78" stroke="#1f2c3f" stroke-width="1.5"/>'
            f'<path d="M {fx} {fy+24} L {fx+20} {fy} L {fx+fw-20} {fy} L {fx+fw} {fy+24}" fill="none" stroke="{accent}" stroke-opacity="0.65" stroke-width="1.6" filter="url(#glow-soft)"/>'
            f'<text x="{fx+20}" y="{fy+28}" class="mono" font-size="14.5" font-weight="700" fill="{accent}" letter-spacing="1.4">{title}</text>'
            f'<text x="{fx+fw-20}" y="{fy+28}" text-anchor="end" class="mono" font-size="11.5" fill="{C_MUTED}" letter-spacing="0.8">{sub}</text>'
            f'<line x1="{fx+18}" y1="{fy+42}" x2="{fx+fw-18}" y2="{fy+42}" stroke="{accent}" stroke-opacity="0.22" stroke-width="1.1"/>'
            f'</g>'
        )

    # Central Glowing MCP/Eval Router Hub with radar ripple
    parts.append(f"""
  <g id="mcp-eval-hub">
    <circle cx="{HUB_X}" cy="{HUB_Y}" r="50" fill="none" stroke="{C_GOLD_BRIGHT}" stroke-width="1.3" opacity="0.6">
      <animate attributeName="r" values="36;108;36" dur="4.2s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.7;0;0.7" dur="4.2s" repeatCount="indefinite"/>
    </circle>
    <circle cx="{HUB_X}" cy="{HUB_Y}" r="82" fill="#0c131d" stroke="{C_GOLD_DIM}" stroke-width="1.8"/>
    <circle cx="{HUB_X}" cy="{HUB_Y}" r="66" fill="none" stroke="{C_GOLD_BRIGHT}" stroke-width="1.5" stroke-dasharray="9 6" class="hub-spin" opacity="0.88" filter="url(#glow-soft)"/>
    <circle cx="{HUB_X}" cy="{HUB_Y}" r="48" fill="none" stroke="{C_ICE}" stroke-width="1.4" stroke-dasharray="5 9" class="hub-spin-rev" opacity="0.82"/>
    <circle cx="{HUB_X}" cy="{HUB_Y}" r="28" fill="#152030" stroke="{C_GOLD_BRIGHT}" stroke-width="1.8" filter="url(#glow-gold)"/>
    <text x="{HUB_X}" y="{HUB_Y-3}" text-anchor="middle" class="mono" font-size="11.5" font-weight="700" fill="{C_GOLD_BRIGHT}">MCP / EVAL</text>
    <text x="{HUB_X}" y="{HUB_Y+12}" text-anchor="middle" class="mono" font-size="9.5" fill="{C_WHITE}">ROUTER</text>
  </g>
""")

    # Layer 1: High-Glow Dual-Rail Industrial Network Fabric + Spines
    parts.append('<g id="layer-ambient-network">')
    busbars = [
        # Division A Admission Rail, Dual Rails & X509-Notary Bridge Rail
        (42, 242, 326, 242, C_GOLD_BRIGHT, "flow-fast"),
        (874, 242, 1158, 242, C_GOLD_BRIGHT, "flow-rev"),
        (42, 468, 1158, 468, C_AMBER, "flow-slow"),
        (42, 478, 1158, 478, C_GOLD_BRIGHT, "flow-fast"),
        (42, 850, 326, 850, C_ICE, "flow-fast"),
        (874, 850, 1158, 850, C_ICE, "flow-rev"),
        # Division B Gateway Rail & Split Rails
        (42, 1104, 326, 1104, C_GREEN_BRIGHT, "flow-fast"),
        (874, 1104, 1158, 1104, C_GREEN_BRIGHT, "flow-rev"),
        (42, 1330, 512, 1330, C_GOLD, "flow-med"),
        (42, 1340, 512, 1340, C_ICE, "flow-rev"),
        (688, 1330, 1158, 1330, C_GOLD, "flow-rev"),
        (688, 1340, 1158, 1340, C_ICE, "flow-med"),
        (42, 1634, 1158, 1634, C_GOLD_BRIGHT, "flow-med"),
        # Division C Prober Rail & Dual Rails
        (42, 1958, 326, 1958, C_ICE, "flow-fast"),
        (874, 1958, 1158, 1958, C_ICE, "flow-rev"),
        (42, 2188, 1158, 2188, C_ICE, "flow-fast"),
        (42, 2198, 1158, 2198, C_GREEN_BRIGHT, "flow-med"),
        # 3 Illuminated Vertical Inter-Division Spines
        (312, 154, 312, 2552, C_AMBER, "flow-slow"),
        (600, 154, 600, 2552, C_GOLD_BRIGHT, "flow-fast"),
        (884, 154, 884, 2552, C_ICE, "flow-med"),
    ]
    for bx1, by1, bx2, by2, col, cls in busbars:
        parts.append(f'<line x1="{bx1}" y1="{by1}" x2="{bx2}" y2="{by2}" stroke="#121a27" stroke-width="5.2"/>')
        parts.append(f'<line x1="{bx1}" y1="{by1}" x2="{bx2}" y2="{by2}" stroke="{col}" stroke-opacity="0.24" stroke-width="3.2"/>')
        parts.append(f'<line x1="{bx1}" y1="{by1}" x2="{bx2}" y2="{by2}" stroke="{col}" stroke-opacity="0.68" stroke-width="1.5" class="{cls}"/>')

    for sx, scol, sdur in [(312, C_AMBER, 4.9), (600, C_GOLD_BRIGHT, 3.2), (884, C_ICE, 4.1)]:
        sd = f"M {sx} 154 L {sx} 2552"
        parts.append(render_particle(sd, sdur, -0.4, scol, 3.2, glow=True))
        parts.append(render_particle(sd, sdur * 1.4, -2.0, C_GREEN_BRIGHT, 2.3, "rect", glow=True))
        parts.append(render_particle(sd, sdur * 1.8, -3.2, C_WHITE, 2.0))

    for idx, u in enumerate(units):
        p = pos[u["name"]]
        div = u["division"]
        if u["name"] in ("X509-Notary", "Codel-Binpack"):
            d_in = make_curved_conduit(p["cx"], 478, p["cx"], p["y"], "bezier")
            d_out = make_curved_conduit(p["cx"], p["y"] + p["h"], p["cx"], 1040, "bezier")
            col, cls = p.get("featured_color", C_ICE), "flow-fast"
        elif p.get("featured") and div == "A":
            d_in = make_curved_conduit(p["cx"], 154, p["cx"], p["y"], "bezier")
            d_out = make_curved_conduit(p["cx"], p["y"] + p["h"], p["cx"], 468, "bezier")
            col, cls = p.get("featured_color", C_GOLD_BRIGHT), "flow-fast"
        elif p.get("featured") and div == "C":
            d_in = make_curved_conduit(p["cx"], 1812, p["cx"], p["y"], "bezier")
            d_out = make_curved_conduit(p["cx"], p["y"] + p["h"], p["cx"], 2188, "bezier")
            col, cls = p.get("featured_color", C_ICE), "flow-fast"
        elif p.get("featured"):
            d_in = make_curved_conduit(p["cx"], 958, p["cx"], p["y"], "bezier")
            d_out = make_curved_conduit(p["cx"], p["y"] + p["h"], HUB_X, HUB_Y, "bezier")
            col, cls = p.get("featured_color", C_GREEN_BRIGHT), "flow-fast"
        elif div == "A":
            d_in = make_curved_conduit(p["cx"] - 36, 468, p["cx"] - 36, p["y"], "chamfer")
            d_out = make_curved_conduit(p["cx"] + 36, p["y"] + p["h"], p["cx"] + 36, 478, "chamfer")
            col, cls = C_AMBER, "flow-med"
        elif div == "B":
            d_in = make_curved_conduit(p["cx"], p["cy"], HUB_X, HUB_Y, "bezier")
            d_out = make_curved_conduit(p["cx"] + 30, p["y"] + p["h"], p["cx"] + 30, 1634, "chamfer")
            col, cls = C_GOLD, "flow-slow"
        else:
            d_in = make_curved_conduit(p["cx"] - 36, 2188, p["cx"] - 36, p["y"], "chamfer")
            d_out = make_curved_conduit(p["cx"] + 36, p["y"] + p["h"], p["cx"] + 36, 2198, "chamfer")
            col, cls = C_ICE, "flow-fast"

        parts.append(f'<path d="{d_in}" fill="none" stroke="#131c2a" stroke-width="3.8"/>')
        parts.append(f'<path d="{d_in}" fill="none" stroke="{col}" stroke-opacity="0.58" stroke-width="1.4" class="{cls}"/>')
        parts.append(f'<path d="{d_out}" fill="none" stroke="{col}" stroke-opacity="0.42" stroke-width="1.2" class="flow-rev"/>')

        dur = seeded_float(f"amb-{idx}", 1.8, 4.4)
        beg = -seeded_float(f"amb-b-{idx}", 0.0, dur)
        parts.append(render_particle(d_in, dur, beg, col, 2.5, glow=(idx % 3 == 0)))
        if idx % 2 == 0:
            parts.append(render_particle(d_out, dur * 1.25, beg * 0.7, C_GOLD_BRIGHT, 2.0, "rect"))

    parts.append("</g>")

    # Layer 2: Multi-Lane Glowing Architectural Pipelines & Junction Hubs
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
        is_gw = s_name in ("Llm-Gateway-Guardrails", "Declarative-Change-Verifier", "Blackbox-Burnrate-Monitor", "K8s-Outbox-Feed-Runtime", "Paged-Affinity-Dispatch", "Idempotent-Sandbox", "Raft-Lsm", "X509-Notary", "Codel-Binpack") or t_name in ("Llm-Gateway-Guardrails", "Declarative-Change-Verifier", "Blackbox-Burnrate-Monitor", "K8s-Outbox-Feed-Runtime", "Paged-Affinity-Dispatch", "Idempotent-Sandbox", "Raft-Lsm", "X509-Notary", "Codel-Binpack")
        lcol = C_GREEN_BRIGHT if ("Llm-Gateway-Guardrails" in (s_name, t_name) or "K8s-Outbox-Feed-Runtime" in (s_name, t_name)) else (C_ICE if ("Blackbox-Burnrate-Monitor" in (s_name, t_name) or "Paged-Affinity-Dispatch" in (s_name, t_name) or "Raft-Lsm" in (s_name, t_name) or "X509-Notary" in (s_name, t_name)) else C_GOLD_BRIGHT)

        parts.append(f'<path d="{d}" fill="none" stroke="#0d131d" stroke-width="6.4"/>')
        parts.append(f'<path d="{d}" fill="none" stroke="{lcol}" stroke-opacity="0.28" stroke-width="3.8"/>')
        parts.append(f'<path d="{d}" fill="none" stroke="{lcol}" stroke-opacity="0.92" stroke-width="1.5" class="flow-fast"/>')

        dur1 = seeded_float(f"link1-{s_name}-{t_name}", 1.6, 3.6)
        dur2 = dur1 * 1.42
        dur3 = dur1 * 1.82
        beg1 = -seeded_float(f"b1-{idx}", 0.0, dur1)
        beg2 = -seeded_float(f"b2-{idx}", 0.0, dur2)
        beg3 = -seeded_float(f"b3-{idx}", 0.0, dur3)
        parts.append(render_particle(d, dur1, beg1, lcol, 3.3, glow=True))
        parts.append(render_particle(d, dur2, beg2, C_WHITE, 2.3, "rect"))
        parts.append(render_particle(d, dur3, beg3, C_ICE if is_gw else C_GREEN_BRIGHT, 2.0))

    junctions = [
        (312, 242, C_GOLD_BRIGHT), (884, 242, C_GOLD_BRIGHT),
        (312, 468, C_AMBER), (600, 468, C_GOLD_BRIGHT), (884, 468, C_AMBER),
        (312, 850, C_ICE), (884, 850, C_ICE),
        (312, 1104, C_GREEN_BRIGHT), (884, 1104, C_GREEN_BRIGHT),
        (312, 1330, C_GOLD_BRIGHT), (884, 1330, C_GOLD_BRIGHT),
        (312, 1634, C_GOLD_BRIGHT), (600, 1634, C_GOLD_BRIGHT), (884, 1634, C_GOLD_BRIGHT),
        (312, 1958, C_ICE), (884, 1958, C_ICE),
        (312, 2188, C_ICE), (600, 2188, C_GREEN_BRIGHT), (884, 2188, C_ICE),
    ]
    for jx, jy, jcol in junctions:
        parts.append(
            f'<circle cx="{jx}" cy="{jy}" r="7.5" fill="#090e16" stroke="{jcol}" stroke-width="2" filter="url(#glow-gold)"/>'
            f'<circle cx="{jx}" cy="{jy}" r="3.0" fill="{jcol}" class="pulse-ok"/>'
        )
    parts.append("</g>")

    # Layer 3: Glowing Bottom Output Network & Live Throughput Waveform (y: 2552..2724)
    wave_d = (
        "M 42 2598 L 140 2598 L 160 2584 L 178 2610 L 198 2576 L 218 2598 L 340 2598 "
        "L 360 2586 L 380 2608 L 400 2580 L 420 2598 L 560 2598 L 580 2582 L 600 2614 "
        "L 620 2574 L 640 2598 L 790 2598 L 810 2586 L 828 2610 L 848 2578 L 868 2598 "
        "L 1010 2598 L 1030 2584 L 1048 2608 L 1068 2582 L 1088 2598 L 1158 2598"
    )
    parts.append('<g id="layer-bottom-network">')
    parts.append(
        f'<rect x="22" y="2552" width="1156" height="172" rx="8" fill="{C_PANEL}" fill-opacity="0.92" stroke="#223146" stroke-width="1.5"/>'
        f'<rect x="22" y="2552" width="220" height="2.2" fill="url(#sweep-grad)">'
        f'  <animate attributeName="x" values="22;958;22" dur="5.8s" repeatCount="indefinite"/>'
        f'</rect>'
        f'<text x="42" y="2576" class="mono" font-size="13" font-weight="700" fill="{C_GOLD_BRIGHT}" letter-spacing="1.2">OUTPUT TELEMETRY &amp; ARTIFACT CONVERGENCE BUS</text>'
        f'<path d="{wave_d}" fill="none" stroke="{C_ICE}" stroke-opacity="0.3" stroke-width="1.4"/>'
        f'<path d="{wave_d}" fill="none" stroke="{C_GREEN_BRIGHT}" stroke-opacity="0.82" stroke-width="1.4" class="flow-fast" filter="url(#glow-soft)"/>'
    )
    parts.append(render_particle(wave_d, 3.8, -0.2, C_GREEN_BRIGHT, 2.8, glow=True))
    parts.append(render_particle(wave_d, 5.2, -1.9, C_ICE, 2.2, glow=True))

    manifolds = [
        (170, 2646, "K8S / IAC BUS", C_AMBER),
        (456, 2646, "EVAL MANIFOLD", C_GOLD_BRIGHT),
        (744, 2646, "MCP &amp; GUARDRAIL", C_ICE),
        (1030, 2646, "SYSTEMS &amp; CV STREAM", C_GREEN_BRIGHT),
    ]
    for mx, my, mlabel, mcol in manifolds:
        parts.append(
            f'<rect x="{mx-122}" y="{my-26}" width="244" height="52" rx="5" fill="#0b111a" stroke="{mcol}" stroke-opacity="0.82" stroke-width="1.5" filter="url(#glow-soft)"/>'
            f'<text x="{mx}" y="{my+5}" text-anchor="middle" class="mono" font-size="12" font-weight="700" fill="{mcol}">{mlabel}</text>'
        )

    trunk_paths = [
        (312, 2508, 170, 2620, C_AMBER, 2.0),
        (312, 2508, 456, 2620, C_GOLD_BRIGHT, 2.5),
        (884, 2508, 744, 2620, C_ICE, 1.9),
        (884, 2508, 1030, 2620, C_GREEN_BRIGHT, 2.4),
        (292, 2646, 334, 2646, C_GOLD_BRIGHT, 1.5),
        (578, 2646, 622, 2646, C_ICE, 1.7),
        (866, 2646, 908, 2646, C_GREEN_BRIGHT, 1.4),
    ]
    for i, (x1, y1, x2, y2, col, dur) in enumerate(trunk_paths):
        d = make_curved_conduit(x1, y1, x2, y2, "bezier")
        parts.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-opacity="0.65" stroke-width="2.0" class="flow-fast"/>')
        parts.append(render_particle(d, dur, -i * 0.4, col, 3.2, glow=True))
        parts.append(render_particle(d, dur * 1.5, -i * 0.7, C_WHITE, 2.2, "rect"))

    parts.append(
        f'<text x="42" y="2706" class="mono" font-size="11" fill="{C_MUTED}">SOURCE: GITHUB API ({escape(data["owner"])}) • SNAPSHOT: {escape(data["generated_at"])} • SOLID GLOW = VERIFIED LINK • DASHED = AMBIENT FABRIC</text>'
    )
    parts.append("</g>")

    # Layer 4: All 37 Project Production Units with 5-Stage Rigorous Workflow Rails & Clickable Links
    parts.append('<g id="layer-production-units">')
    for u in units:
        name = u["name"]
        p = pos[name]
        x, y, w, h = p["x"], p["y"], p["w"], p["h"]
        is_feat = p.get("featured", False)
        ci = u["ci_state"]
        scol = ci_color(ci)
        pulse_cls = "pulse-fail" if ci == "failing" else ("pulse-warn" if ci == "warning" else "pulse-ok")
        div_accent = C_GREEN_BRIGHT if is_feat else (C_AMBER if u["division"] == "A" else (C_GOLD_BRIGHT if u["division"] == "B" else C_ICE))

        pipe_y = y + h - 22
        sx, ex = x + 18, x + w - 18
        span = ex - sx
        pipe_d = (
            f"M {sx:.1f} {pipe_y:.1f} L {sx + span*0.25:.1f} {pipe_y - 7:.1f} "
            f"L {sx + span*0.50:.1f} {pipe_y - 9:.1f} L {sx + span*0.75:.1f} {pipe_y - 7:.1f} L {ex:.1f} {pipe_y:.1f}"
        )
        dur = seeded_float(f"unit-{name}", 1.5, 5.2)
        beg1 = -seeded_float(f"ub1-{name}", 0.0, dur)
        beg2 = -seeded_float(f"ub2-{name}", 0.0, dur)
        beg3 = -seeded_float(f"ub3-{name}", 0.0, dur)

        max_name = 40 if is_feat else 24
        disp_name = name if len(name) <= max_name else name[: max_name - 2] + ".."
        role_txt = escape(u["role"][:52] if is_feat else u["role"][:30])
        lang_txt = escape(u["language"])
        ci_txt = ci_label(ci, u["workflow_count"])
        rel_txt = f" • {u['latest_release']}" if u.get("latest_release") else ""
        stars_txt = f"★{u['stars']}" if u["stars"] > 0 else ""

        unit_url = escape(u.get("url") or f"https://github.com/{data['owner']}/{name}")
        parts.append(f'<a href="{unit_url}" target="_blank" rel="noopener noreferrer" class="unit-link">')
        parts.append(f'<title>{escape(name)} — Open repository on GitHub</title>')
        parts.append(f'<g id="unit-{escape(name)}">')

        if is_feat:
            fcol = p.get("featured_color", C_GREEN_BRIGHT)
            fbadge = p.get("featured_badge", "FEATURED GATEWAY")
            parts.append(
                f'<rect class="unit-shell" x="{x}" y="{y}" width="{w}" height="{h}" rx="7" fill="url(#featured-grad)" stroke="{fcol}" stroke-opacity="0.88" stroke-width="1.9" filter="url(#glow-soft)"/>'
                f'<rect x="{x}" y="{y}" width="6" height="{h}" rx="2" fill="{fcol}"/>'
                f'<text x="{x+w-16}" y="{y+25}" text-anchor="end" class="mono" font-size="9.5" font-weight="700" fill="{fcol}" letter-spacing="0.8">{escape(fbadge)}</text>'
            )
        else:
            parts.append(
                f'<rect class="unit-shell" x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{C_UNIT_BG}" stroke="{C_UNIT_BORDER}" stroke-width="1.4"/>'
                f'<rect x="{x}" y="{y}" width="4.5" height="{h}" rx="2" fill="{scol}" opacity="0.95"/>'
            )

        if ci == "failing":
            parts.append(
                f'<rect x="{x-1.8}" y="{y-1.8}" width="{w+3.6}" height="{h+3.6}" rx="7.5" fill="none" stroke="{C_CRIMSON}" stroke-width="1.4" class="pulse-fail" filter="url(#glow-soft)"/>'
            )

        parts.append(
            f'<circle cx="{x+18}" cy="{y+22}" r="5.2" fill="{scol}" class="{pulse_cls}" filter="url(#glow-gold)"/>'
            f'<text x="{x+31}" y="{y+27}" class="mono" font-size="{"15" if is_feat else "13.5"}" font-weight="700" fill="{C_WHITE}">{escape(disp_name)}</text>'
        )
        parts.append(
            f'<text x="{x+16}" y="{y+49}" class="sans" font-size="{"12.2" if is_feat else "11.5"}" fill="{C_MUTED}">{role_txt}</text>'
            f'<text x="{x+16}" y="{y+70}" class="mono" font-size="11" font-weight="600" fill="{div_accent}">{lang_txt}{escape(rel_txt)}</text>'
            f'<text x="{x+w-14}" y="{y+70}" text-anchor="end" class="mono" font-size="11" font-weight="700" fill="{scol}">{ci_txt}</text>'
        )
        if stars_txt:
            parts.append(
                f'<text x="{x+w-14}" y="{y+49}" text-anchor="end" class="mono" font-size="10.5" font-weight="700" fill="{C_GOLD_BRIGHT}">{stars_txt}</text>'
            )

        parts.append(
            f'<path d="{pipe_d}" fill="none" stroke="#182231" stroke-width="3.2"/>'
            f'<path d="{pipe_d}" fill="none" stroke="{div_accent}" stroke-opacity="0.7" stroke-width="1.4" class="flow-fast"/>'
        )
        parts.append(render_particle(pipe_d, dur, beg1, div_accent, 2.8, glow=True))
        parts.append(render_particle(pipe_d, dur * 1.32, beg2, scol, 2.1, "rect"))
        if is_feat:
            parts.append(render_particle(pipe_d, dur * 0.85, beg3, C_GOLD_BRIGHT, 2.4, glow=True))
        parts.append(render_stage_nodes(x, y, w, h, ci, div_accent))
        parts.append("</g>")
        parts.append("</a>")

    parts.append("</g>")

    # Layer 5: Glowing Top Industrial Monitoring Strip (y: 16..100)
    ci_c = summary["ci_counts"]
    parts.append(f"""
  <g id="layer-top-monitoring-strip">
    <rect x="22" y="16" width="1156" height="84" rx="8" fill="url(#header-grad)" stroke="{C_GOLD_DIM}" stroke-width="1.6"/>
    <rect x="22" y="16" width="220" height="2.4" fill="url(#sweep-grad)">
      <animate attributeName="x" values="22;958;22" dur="5.2s" repeatCount="indefinite"/>
    </rect>
    <rect x="22" y="98" width="220" height="2" fill="url(#sweep-grad)">
      <animate attributeName="x" values="958;22;958" dur="6.4s" repeatCount="indefinite"/>
    </rect>
    <circle cx="48" cy="46" r="7.5" fill="{C_GREEN_BRIGHT}" class="pulse-ok" filter="url(#glow-gold)"/>
    <text x="66" y="46" class="mono" font-size="18" font-weight="700" fill="{C_WHITE}" letter-spacing="1.6">AT1URI // CONVERGENCE</text>
    <text x="66" y="68" class="mono" font-size="11.5" fill="{C_GOLD_BRIGHT}" letter-spacing="0.7">{summary['total_units']} AUTONOMOUS UNITS • 3 DIVISIONS • {summary['total_workflows']} GITHUB ACTIONS WORKFLOWS</text>
    <text x="66" y="86" class="mono" font-size="10.5" fill="{C_MUTED}">5-STAGE GATES (SRC/BLD/SEC/TST/OPS) = REAL CI • PARTICLES = AMBIENT MOTION</text>

    <g transform="translate(690, 30)">
      <rect x="0" y="0" width="110" height="54" rx="5" fill="#090e16" stroke="{C_GREEN_BRIGHT}" stroke-opacity="0.72" filter="url(#glow-soft)"/>
      <text x="55" y="20" text-anchor="middle" class="mono" font-size="10" fill="{C_MUTED}">CI PASSING</text>
      <text x="55" y="43" text-anchor="middle" class="mono" font-size="19" font-weight="700" fill="{C_GREEN_BRIGHT}">{ci_c['passing']}</text>

      <rect x="120" y="0" width="110" height="54" rx="5" fill="#090e16" stroke="{C_CRIMSON}" stroke-opacity="0.72" filter="url(#glow-soft)"/>
      <text x="175" y="20" text-anchor="middle" class="mono" font-size="10" fill="{C_MUTED}">CI FAILING</text>
      <text x="175" y="43" text-anchor="middle" class="mono" font-size="19" font-weight="700" fill="{C_CRIMSON}">{ci_c['failing']}</text>

      <rect x="240" y="0" width="110" height="54" rx="5" fill="#090e16" stroke="{C_WARN}" stroke-opacity="0.72"/>
      <text x="295" y="20" text-anchor="middle" class="mono" font-size="10" fill="{C_MUTED}">WARN / SKIP</text>
      <text x="295" y="43" text-anchor="middle" class="mono" font-size="19" font-weight="700" fill="{C_WARN}">{ci_c['warning']}</text>

      <rect x="360" y="0" width="110" height="54" rx="5" fill="#090e16" stroke="{C_ICE}" stroke-opacity="0.6"/>
      <text x="415" y="20" text-anchor="middle" class="mono" font-size="10" fill="{C_MUTED}">NO WORKFLOW</text>
      <text x="415" y="43" text-anchor="middle" class="mono" font-size="19" font-weight="700" fill="{C_WHITE}">{ci_c['none'] + ci_c['configured_no_runs']}</text>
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
