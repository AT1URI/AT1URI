#!/usr/bin/env python3
"""Generate README.md displaying the AT1URI // CONVERGENCE SVG and Audio Telemetry Strip."""

from pathlib import Path

SONG_URL = "https://www.youtube.com/watch?v=QNGCMgvcbpA"


def main():
    root = Path(__file__).resolve().parent.parent
    content = (
        '<div align="center">\n\n'
        '<img src="./assets/factory/factory.svg" width="100%" '
        'alt="AT1URI // CONVERGENCE — 32 Autonomous Production Units across 3 Engineering Divisions"/>\n\n'
        f'<a href="{SONG_URL}">\n'
        '  <img src="./assets/factory/audio-module.svg" width="100%" '
        'alt="Audio Telemetry — Wake Me Up (Single Version) - The Weeknd feat. Justice (Click to Play)"/>\n'
        '</a>\n\n'
        '</div>\n'
    )
    (root / "README.md").write_text(content, encoding="utf-8")
    print("Generated README.md with CONVERGENCE + Audio Telemetry Strip")


if __name__ == "__main__":
    main()
