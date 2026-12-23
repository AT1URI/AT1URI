#!/usr/bin/env python3
"""Verify Living Factory integrity, GitHub compatibility, and 32-unit coverage."""

import json
import xml.etree.ElementTree as ET
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent.parent
    data = json.loads((root / "assets" / "factory" / "factory-data.json").read_text(encoding="utf-8"))
    svg_text = (root / "assets" / "factory" / "factory.svg").read_text(encoding="utf-8")
    readme_text = (root / "README.md").read_text(encoding="utf-8")

    units = data["units"]
    assert len(units) == 35, f"Expected 35 units, got {len(units)}"
    assert {u["division"] for u in units} == {"A", "B", "C"}

    # Ensure metadata collection actually populated primary languages (catches UTF-8 decode issues)
    multi_count = sum(1 for u in units if u.get("language") == "Multi")
    assert multi_count < len(units) // 2, f"Too many units missing language metadata ({multi_count}/{len(units)} Multi)"

    # Parse SVG as strict XML
    ET.fromstring(svg_text)

    # GitHub SVG sanitization compatibility checks
    assert "<script" not in svg_text.lower(), "SVG must not contain <script> tags"
    assert "foreignobject" not in svg_text.lower(), "SVG should avoid foreignObject for GitHub compatibility"
    assert "prefers-reduced-motion" in svg_text, "SVG must respect prefers-reduced-motion"
    assert svg_text.count("<animateMotion") >= 64, "Expected >= 64 simultaneous animateMotion particles"

    # Verify every unit appears in SVG with a clickable repository link and README embeds factory.svg
    assert "assets/factory/factory.svg" in readme_text, "README.md must embed assets/factory/factory.svg"
    for u in units:
        name = u["name"]
        url = u["url"]
        assert f'id="unit-{name}"' in svg_text, f"Missing unit-{name} in factory.svg"
        assert f'href="{url}"' in svg_text, f"Missing clickable repo link for {name} in factory.svg"

    # Verify web files exist
    for rel in ("index.html", "assets/factory/factory.css", "assets/factory/factory.js", ".github/workflows/update-factory.yml"):
        assert (root / rel).exists(), f"Missing {rel}"

    print(f"ALL CHECKS PASSED: {len(units)} units verified, {svg_text.count('<animateMotion')} animateMotion streams, SVG XML valid.")


if __name__ == "__main__":
    main()
