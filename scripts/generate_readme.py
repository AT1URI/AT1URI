#!/usr/bin/env python3
"""Generate README.md displaying AT1URI // CONVERGENCE linked to the uploaded audio."""

from pathlib import Path

AUDIO_URL = "https://github.com/AT1URI/AT1URI/raw/main/assets/factory/wake-me-up.mp3"


def main():
    root = Path(__file__).resolve().parent.parent
    content = (
        '<div align="center">\n\n'
        f'<a href="{AUDIO_URL}">\n'
        '  <img src="./assets/factory/factory.svg" width="100%" '
        'alt="AT1URI // CONVERGENCE — 32 Autonomous Production Units (Click to Play Audio)"/>\n'
        '</a>\n\n'
        '</div>\n'
    )
    (root / "README.md").write_text(content, encoding="utf-8")
    print("Generated README.md with top-bar audio play link")


if __name__ == "__main__":
    main()
