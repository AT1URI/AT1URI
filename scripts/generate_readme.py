#!/usr/bin/env python3
"""Generate README.md displaying only the AT1URI // CONVERGENCE SVG with cache-busting."""

import json
import re
from pathlib import Path


def main():
    root = Path(__file__).resolve().parent.parent
    data = json.loads((root / "assets" / "factory" / "factory-data.json").read_text(encoding="utf-8"))
    total_units = data["summary"]["total_units"]
    version_tag = re.sub(r"[^0-9]", "", data["generated_at"])
    svg_url = f"https://raw.githubusercontent.com/AT1URI/AT1URI/main/assets/factory/factory.svg?v={version_tag}"

    content = (
        '<div align="center">\n\n'
        f'<img src="{svg_url}" width="100%" '
        f'alt="AT1URI // CONVERGENCE — {total_units} Autonomous Production Units across 3 Engineering Divisions"/>\n\n'
        '</div>\n'
    )
    (root / "README.md").write_text(content, encoding="utf-8")
    print(f"Generated README.md ({total_units} units, v={version_tag})")


if __name__ == "__main__":
    main()
