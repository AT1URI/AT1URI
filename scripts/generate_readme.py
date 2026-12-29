#!/usr/bin/env python3
"""Generate README.md with the AT1URI // CONVERGENCE SVG and live 10-project infrastructure index."""

import json
import re
from pathlib import Path

INTERACTIVE_URL = "https://at1uri.github.io/AT1URI/"

INFRA_PORTFOLIO = [
    ("Eks-Slo-Platform", "Flagship", "Go K8s Operator, Argo Rollouts, EKS, Python/React"),
    ("Privatelink-Serverless-api", "Flagship", "PrivateLink, Aurora Serverless v2, RDS Proxy, SQS/DLQ, Node.js"),
    ("Gitops-OTel-chaos-platform", "Flagship", "GitOps, OpenTelemetry, Chaos Mesh, Kyverno, fail-open Redis"),
    ("Azure-Zero-Trust-Aks", "Cloud & Security", "Private AKS, Workload Identity, Key Vault CSI, Distroless Rust"),
    ("Immutable-Edge-To-Rds", "Cloud & Security", "Zero-SSH AWS 3-tier, Packer AL2023 AMI, systemd, KMS RDS, Go"),
    ("Cloudfront-Origin-Shield-Iac", "Cloud & Security", "CloudFront Origin Shield, WAFv2, private ASG/Aurora, Rust"),
    ("Llm-Gateway-Guardrails", "Systems & Guardrails", "PII/secret redaction, RPM/TPM quotas, circuit breaker, Rust"),
    ("Declarative-Change-Verifier", "Systems & Guardrails", "Plan-JSON admission gate, blast-radius scoring, OPA/Rego, Go"),
    ("Blackbox-Burnrate-Monitor", "Systems & Guardrails", "Synthetic HTTP/JSON contract prober, SRE burn-rate alerts, Rust"),
    ("K8s-Outbox-Feed-Runtime", "Systems & Guardrails", "Transactional outbox, idempotency, keyset pagination, private EKS, Rust"),
]

CI_BADGES = {
    "passing": "![passing](https://img.shields.io/badge/CI-passing-2ea043)",
    "failing": "![failing](https://img.shields.io/badge/CI-failing-cf222e)",
    "warning": "![warning](https://img.shields.io/badge/CI-warning-d29922)",
    "running": "![running](https://img.shields.io/badge/CI-running-1f6feb)",
}


def build_portfolio_section(units_by_name: dict) -> str:
    rows = []
    for idx, (repo_name, tier, focus) in enumerate(INFRA_PORTFOLIO, start=1):
        unit = units_by_name.get(repo_name.lower(), {})
        display_name = unit.get("name", repo_name)
        url = unit.get("url", f"https://github.com/AT1URI/{repo_name}")
        ci_state = unit.get("ci_state", "none")
        badge = CI_BADGES.get(ci_state, f"`{ci_state}`")
        rows.append(f"| {idx} | [`{display_name}`]({url}) | {tier} | {focus} | {badge} |")

    table = "\n".join(rows)
    return (
        "\n---\n\n"
        "### Cloud, Platform, SRE & Distributed Systems Portfolio\n\n"
        "Ten standalone repositories covering Kubernetes operators, zero-trust cloud IaC, "
        "GitOps/observability, policy gates, and reliable distributed runtimes — "
        "live CI state refreshed every 6 hours from the map above.\n\n"
        "| # | Repository | Track | Engineering Focus | CI |\n"
        "|---:|---|---|---|---|\n"
        f"{table}\n"
    )


def main():
    root = Path(__file__).resolve().parent.parent
    data = json.loads((root / "assets" / "factory" / "factory-data.json").read_text(encoding="utf-8"))
    total_units = data["summary"]["total_units"]
    version_tag = re.sub(r"[^0-9]", "", data["generated_at"])
    svg_url = f"https://raw.githubusercontent.com/AT1URI/AT1URI/main/assets/factory/factory.svg?v={version_tag}"
    units_by_name = {u["name"].lower(): u for u in data.get("units", [])}

    content = (
        '<div align="center">\n\n'
        f'<a href="{INTERACTIVE_URL}">\n'
        f'  <img src="{svg_url}" width="100%" '
        f'alt="AT1URI // CONVERGENCE — {total_units} Autonomous Production Units (Click to open interactive clickable map)"/>\n'
        '</a>\n\n'
        '</div>\n'
        f'{build_portfolio_section(units_by_name)}'
    )
    (root / "README.md").write_text(content, encoding="utf-8")
    print(f"Generated README.md ({total_units} units, {len(INFRA_PORTFOLIO)} infra highlights, v={version_tag})")


if __name__ == "__main__":
    main()
