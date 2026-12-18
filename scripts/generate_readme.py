#!/usr/bin/env python3
"""Generate README.md displaying only the Living Engineering Factory SVG."""

from pathlib import Path


def main():
    root = Path(__file__).resolve().parent.parent
    content = (
        '<div align="center">\n\n'
        '<img src="./assets/factory/factory.svg" width="100%" '
        'alt="AT1URI Living Engineering Factory — 32 Autonomous Production Units across 3 Engineering Divisions"/>\n\n'
        '</div>\n'
    )
    (root / "README.md").write_text(content, encoding="utf-8")
    print("Generated clean SVG-only README.md")


if __name__ == "__main__":
    main()
