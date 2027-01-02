#!/usr/bin/env python3
"""Generate README.md displaying AT1URI // CONVERGENCE + Merged Open Source Contributions SVG."""

import hashlib
import json
import re
from pathlib import Path

INTERACTIVE_URL = "https://at1uri.github.io/AT1URI/"


def main():
    root = Path(__file__).resolve().parent.parent
    data = json.loads((root / "assets" / "factory" / "factory-data.json").read_text(encoding="utf-8"))
    oss = json.loads((root / "assets" / "factory" / "oss-contributions.json").read_text(encoding="utf-8"))
    total_units = data["summary"]["total_units"]
    version_tag = re.sub(r"[^0-9]", "", data["generated_at"])
    oss_hash = hashlib.sha256((root / "assets" / "factory" / "oss-merges.svg").read_bytes()).hexdigest()[:8]
    factory_url = f"https://raw.githubusercontent.com/AT1URI/AT1URI/main/assets/factory/factory.svg?v={version_tag}"
    oss_url = f"https://raw.githubusercontent.com/AT1URI/AT1URI/main/assets/factory/oss-merges.svg?v={version_tag}-{oss_hash}"

    links = " &nbsp;•&nbsp; ".join(
        f'<a href="{item["url"]}"><b>{item["repo"]} #{item["number"]}</b></a>'
        for item in oss
    )

    content = (
        '<div align="center">\n\n'
        f'<a href="{INTERACTIVE_URL}">\n'
        f'  <img src="{factory_url}" width="100%" '
        f'alt="AT1URI // CONVERGENCE — {total_units} Autonomous Production Units (Click to open interactive clickable map)"/>\n'
        '</a>\n\n'
        f'<img src="{oss_url}" width="100%" '
        f'alt="Upstream Open Source — {len(oss)} Merged Pull Requests"/>\n\n'
        f'<p><sub>{links}</sub></p>\n\n'
        '</div>\n'
    )
    (root / "README.md").write_text(content, encoding="utf-8")
    print(f"Generated README.md ({total_units} units, {len(oss)} OSS PRs, v={version_tag})")


if __name__ == "__main__":
    main()
