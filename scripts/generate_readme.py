#!/usr/bin/env python3
"""Generate README.md from assets/factory/factory-data.json."""

import json
from pathlib import Path

DIV_TITLES = {
    "A": "Division A — Infrastructure Foundry (Cloud, Kubernetes, IaC & Distributed Systems)",
    "B": "Division B — Intelligence Laboratory (AI Engineering, LLM Evaluation, Agents & MCP)",
    "C": "Division C — Systems Research Laboratory (Systems, Benchmarking, Geospatial & CV)",
}

CI_MAP = {
    "passing": "Passing",
    "failing": "Failing",
    "warning": "Warn / Skipped",
    "running": "Running",
    "configured_no_runs": "Configured (No Runs)",
    "none": "None",
}


def main():
    root = Path(__file__).resolve().parent.parent
    data = json.loads((root / "assets" / "factory" / "factory-data.json").read_text(encoding="utf-8"))
    units = data["units"]
    s = data["summary"]
    c = s["ci_counts"]

    lines = [
        '<div align="center">',
        "",
        '<img src="./assets/factory/factory.svg" width="100%" alt="AT1URI Living Engineering Factory — 32 Autonomous Production Units across 3 Engineering Divisions"/>',
        "",
        "</div>",
        "",
        "<details>",
        f'<summary><b>TELEMETRY MANIFEST // 32 PRODUCTION UNITS • {s["total_workflows"]} WORKFLOWS • {c["passing"]} PASSING / {c["failing"]} FAILING / {c["warning"]} WARN / {c["none"] + c["configured_no_runs"]} NO-CI</b></summary>',
        "",
        f'> **Telemetry Honesty Notice:** Status LEDs and workflow badges reflect real GitHub Actions API state at snapshot `{data["generated_at"]}`. Particle motion inside `factory.svg` represents continuous ambient system activity, not live workflow execution.',
        "",
    ]

    for div_key in ("A", "B", "C"):
        lines.append(f"### {DIV_TITLES[div_key]}")
        lines.append("")
        lines.append("| Unit | Role | Language | Workflows | Latest CI State |")
        lines.append("| :--- | :--- | :--- | :--- | :--- |")
        for u in [x for x in units if x["division"] == div_key]:
            wf_cell = f"{u['workflow_count']}"
            ci_text = CI_MAP.get(u["ci_state"], u["ci_state"])
            if u["workflows"]:
                wf_file = u["workflows"][0]["path"].split("/")[-1]
                badge = f"![CI](https://github.com/AT1URI/{u['name']}/actions/workflows/{wf_file}/badge.svg)"
                ci_cell = f"{badge} ({ci_text})"
            else:
                ci_cell = ci_text
            lines.append(f"| [**{u['name']}**]({u['url']}) | {u['role']} | `{u['language']}` | {wf_cell} | {ci_cell} |")
        lines.append("")

    lines.append("</details>")
    lines.append("")

    (root / "README.md").write_text("\n".join(lines), encoding="utf-8")
    print("Generated README.md")


if __name__ == "__main__":
    main()
