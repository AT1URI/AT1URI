#!/usr/bin/env python3
"""Collect real-time repository metadata and GitHub Actions workflow status for all 32 Living Factory units."""

import concurrent.futures
import datetime
import json
import os
import subprocess
import urllib.error
import urllib.request
from pathlib import Path

OWNER = "AT1URI"

# Authoritative 32-project inventory across 3 engineering divisions.
INVENTORY = [
    # Division A — Infrastructure Foundry (Cloud, Kubernetes, IaC & Distributed Systems)
    ("A", "Target-Reconciliation-Service", "K8s Reliability Control Plane"),
    ("A", "Eks-Slo-Platform", "AWS EKS 3-Tier SLO Platform"),
    ("A", "Privatelink-Serverless-api", "Zero-Egress PrivateLink API"),
    ("A", "Terraform-aws-ecs-blue-green", "ECS Canary Blue/Green IaC"),
    ("A", "Terraform-Org-Governance", "AWS Orgs Governance IaC"),
    ("A", "Sagemaker-Vision-MLops", "SageMaker Vision MLOps"),
    ("A", "RouteKernel", "Edge Reverse Proxy & TLS"),
    ("A", "DevPlatform", "AI-Native Delivery Control Plane"),
    ("A", "Gitops-OTel-chaos-platform", "EKS GitOps & Chaos Platform"),
    ("A", "Azure-Zero-Trust-Aks", "Zero-Trust Azure AKS Platform"),
    ("A", "Immutable-Edge-To-Rds", "Zero-SSH AWS 3-Tier Go/RDS"),
    ("A", "Cloudfront-Origin-Shield-Iac", "CloudFront Shield + Rust Guard"),
    ("A", "Declarative-Change-Verifier", "Pre-Apply IaC Gate & Reconciler"),
    ("A", "K8s-Outbox-Feed-Runtime", "Multi-Tenant EKS Outbox Runtime"),
    ("A", "X509-Notary", "SPIFFE mTLS & DSSE Merkle Notary"),
    ("A", "Codel-Binpack", "CoDel + Spot Bin-Packing Engine"),
    # Division B — Intelligence Laboratory (AI Engineering, LLM Evaluation, Agents & MCP)
    ("B", "LLM-Hallucination-Detector", "Sub-ms Fact Verification"),
    ("B", "RAG-Attest", "Zig Edge RAG Attestation"),
    ("B", "Mcp-Authz-Proxy", "MCP Zero-Trust Authz Proxy"),
    ("B", "Eval-Boundary-Controller", "Rust Blast-Radius Eval Gate"),
    ("B", "Model-Lens", "LLM & Agent Observability"),
    ("B", "PromptTestKit", "Prompt Regression Gates"),
    ("B", "EvalCore", "LLM Quality Engineering"),
    ("B", "Agentcore-Architecture-Harness", "Bedrock AgentCore Architect"),
    ("B", "DiffMind", "AI PR Intelligence & Review"),
    ("B", "Runloop", "Autonomous SWE Workflows"),
    ("B", "Mcp-Server-Atlas", "591-Server MCP Directory"),
    ("B", "Token-Tariff", "Claude Token Spend Auditor"),
    ("B", "Aevora", "Autonomous Web Action Agent"),
    ("B", "GraphForge", "Stateful Agent Playground"),
    ("B", "Llm-Gateway-Guardrails", "Zero-Trust AI Inference Gateway"),
    ("B", "Paged-Affinity-Dispatch", "PagedAttention Radix Cache Router"),
    # Division C — Systems Research Laboratory (Systems, Benchmarking, Geospatial & CV)
    ("C", "Oriel", "Rust Semantic Search Engine"),
    ("C", "CoreMach9", "C++ Drogon HTTP Perf Lab"),
    ("C", "LoadMach9", "Node.js Load Benchmark Lab"),
    ("C", "FrameworkFaceoff", "Cross-Framework Benchmark"),
    ("C", "Synoptic", "Geospatial Intelligence"),
    ("C", "Orbiscope", "Terrain Image Geolocation"),
    ("C", "EDWIN", "Vision & Swarm OSINT"),
    ("C", "BackSeat", "ADAS Perception & Control"),
    ("C", "NeuroMirror", "WebGL 60FPS Neural X-Ray"),
    ("C", "SnapVanish", "Gesture Webcam CV Effects"),
    ("C", "Blackbox-Burnrate-Monitor", "SRE Multi-Window Burn-Rate Prober"),
    ("C", "Idempotent-Sandbox", "Wasm Capability Sandbox Runtime"),
    ("C", "Raft-Lsm", "Raft Consensus + LSM-Tree Engine"),
]

# Verified architectural & domain pipeline relationships across the 38 units.
ARCHITECTURAL_LINKS = [
    ("DevPlatform", "Runloop", "orchestrates"),
    ("DevPlatform", "Eks-Slo-Platform", "deploys-to"),
    ("Gitops-OTel-chaos-platform", "Eks-Slo-Platform", "eks-gitops"),
    ("Gitops-OTel-chaos-platform", "Target-Reconciliation-Service", "chaos-reconcile"),
    ("Azure-Zero-Trust-Aks", "Eks-Slo-Platform", "multi-cloud-k8s"),
    ("Azure-Zero-Trust-Aks", "Gitops-OTel-chaos-platform", "kyverno-cosign"),
    ("Azure-Zero-Trust-Aks", "Target-Reconciliation-Service", "zero-trust-k8s"),
    ("Immutable-Edge-To-Rds", "Privatelink-Serverless-api", "aws-zero-trust"),
    ("Immutable-Edge-To-Rds", "Terraform-aws-ecs-blue-green", "immutable-deploy"),
    ("Terraform-Org-Governance", "Immutable-Edge-To-Rds", "kms-org-guardrails"),
    ("Cloudfront-Origin-Shield-Iac", "Immutable-Edge-To-Rds", "origin-guard-edge"),
    ("Cloudfront-Origin-Shield-Iac", "Privatelink-Serverless-api", "waf-aurora-v2"),
    ("Cloudfront-Origin-Shield-Iac", "RouteKernel", "rate-limit-proxy"),
    ("Declarative-Change-Verifier", "Terraform-Org-Governance", "opa-rego-gate"),
    ("Declarative-Change-Verifier", "Terraform-aws-ecs-blue-green", "plan-admission"),
    ("Declarative-Change-Verifier", "Cloudfront-Origin-Shield-Iac", "drift-reconcile"),
    ("Declarative-Change-Verifier", "Immutable-Edge-To-Rds", "kms-state-lock"),
    ("Declarative-Change-Verifier", "Eval-Boundary-Controller", "blast-radius"),
    ("K8s-Outbox-Feed-Runtime", "Eks-Slo-Platform", "private-eks"),
    ("K8s-Outbox-Feed-Runtime", "Privatelink-Serverless-api", "outbox-dlq-idem"),
    ("K8s-Outbox-Feed-Runtime", "Gitops-OTel-chaos-platform", "cosign-distroless"),
    ("K8s-Outbox-Feed-Runtime", "Target-Reconciliation-Service", "tenant-runtime"),
    ("K8s-Outbox-Feed-Runtime", "Blackbox-Burnrate-Monitor", "slo-probes"),
    ("X509-Notary", "Declarative-Change-Verifier", "dsse-provenance"),
    ("X509-Notary", "Azure-Zero-Trust-Aks", "spiffe-mtls"),
    ("X509-Notary", "Idempotent-Sandbox", "merkle-audit-log"),
    ("X509-Notary", "Mcp-Authz-Proxy", "svid-identity"),
    ("X509-Notary", "K8s-Outbox-Feed-Runtime", "signed-attestation"),
    ("Codel-Binpack", "Eks-Slo-Platform", "spot-binpack"),
    ("Codel-Binpack", "Target-Reconciliation-Service", "reclamation-drain"),
    ("Codel-Binpack", "Paged-Affinity-Dispatch", "gradient2-codel"),
    ("Codel-Binpack", "Token-Tariff", "unit-cost-ledger"),
    ("Codel-Binpack", "Blackbox-Burnrate-Monitor", "spike-benchmarks"),
    ("Model-Lens", "Gitops-OTel-chaos-platform", "otel-traces"),
    ("Eks-Slo-Platform", "Target-Reconciliation-Service", "reconciles"),
    ("Terraform-aws-ecs-blue-green", "Eks-Slo-Platform", "canary-iac"),
    ("Terraform-Org-Governance", "Privatelink-Serverless-api", "governs"),
    ("Sagemaker-Vision-MLops", "BackSeat", "vision-mlops"),
    ("RouteKernel", "CoreMach9", "edge-perf"),
    ("RouteKernel", "LoadMach9", "load-profile"),
    ("Model-Lens", "Eks-Slo-Platform", "telemetry"),
    ("Model-Lens", "Runloop", "agent-traces"),
    ("Token-Tariff", "Model-Lens", "cost-telemetry"),
    ("Mcp-Authz-Proxy", "Mcp-Server-Atlas", "governs"),
    ("Agentcore-Architecture-Harness", "Mcp-Authz-Proxy", "uses-mcp"),
    ("LLM-Hallucination-Detector", "EvalCore", "verifies"),
    ("RAG-Attest", "Oriel", "retrieves"),
    ("PromptTestKit", "EvalCore", "gates"),
    ("Eval-Boundary-Controller", "EvalCore", "bounds"),
    ("DiffMind", "Runloop", "pr-feedback"),
    ("Aevora", "GraphForge", "agent-graph"),
    ("Llm-Gateway-Guardrails", "Eks-Slo-Platform", "distroless-eks"),
    ("Llm-Gateway-Guardrails", "Mcp-Authz-Proxy", "zero-trust-ai"),
    ("Llm-Gateway-Guardrails", "Model-Lens", "token-telemetry"),
    ("Llm-Gateway-Guardrails", "LLM-Hallucination-Detector", "pre-egress-guard"),
    ("Llm-Gateway-Guardrails", "Token-Tariff", "rpm-tpm-budget"),
    ("Paged-Affinity-Dispatch", "Llm-Gateway-Guardrails", "inference-dispatch"),
    ("Paged-Affinity-Dispatch", "Model-Lens", "gpu-batch-traces"),
    ("Paged-Affinity-Dispatch", "Token-Tariff", "prefix-cache-savings"),
    ("Paged-Affinity-Dispatch", "RAG-Attest", "radix-prefix-cache"),
    ("Paged-Affinity-Dispatch", "CoreMach9", "latency-benchmarks"),
    ("CoreMach9", "FrameworkFaceoff", "benchmarks"),
    ("LoadMach9", "FrameworkFaceoff", "benchmarks"),
    ("Synoptic", "Orbiscope", "spatial-data"),
    ("EDWIN", "NeuroMirror", "cv-landmarks"),
    ("EDWIN", "SnapVanish", "cv-segmentation"),
    ("BackSeat", "EDWIN", "perception-stream"),
    ("Blackbox-Burnrate-Monitor", "Eks-Slo-Platform", "slo-burnrate"),
    ("Blackbox-Burnrate-Monitor", "Gitops-OTel-chaos-platform", "otel-probes"),
    ("Blackbox-Burnrate-Monitor", "Target-Reconciliation-Service", "alert-reconcile"),
    ("Blackbox-Burnrate-Monitor", "CoreMach9", "http-probing"),
    ("Blackbox-Burnrate-Monitor", "FrameworkFaceoff", "latency-slo"),
    ("Idempotent-Sandbox", "K8s-Outbox-Feed-Runtime", "idempotent-replay"),
    ("Idempotent-Sandbox", "Mcp-Authz-Proxy", "capability-sandbox"),
    ("Idempotent-Sandbox", "Runloop", "agent-sandbox"),
    ("Idempotent-Sandbox", "Target-Reconciliation-Service", "audit-chain"),
    ("Idempotent-Sandbox", "Llm-Gateway-Guardrails", "cosign-distroless"),
    ("Raft-Lsm", "Idempotent-Sandbox", "crc32-fsync-wal"),
    ("Raft-Lsm", "Oriel", "storage-index"),
    ("Raft-Lsm", "Target-Reconciliation-Service", "raft-consensus"),
    ("Raft-Lsm", "CoreMach9", "rust-cpp-storage"),
    ("Raft-Lsm", "K8s-Outbox-Feed-Runtime", "durable-wal"),
]


def gh_get(endpoint: str):
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        url = f"https://api.github.com/{endpoint.lstrip('/')}"
        req = urllib.request.Request(
            url,
            headers={
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {token}",
                "User-Agent": "AT1URI-Living-Factory",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.URLError:
            return None

    for attempt in range(2):
        try:
            res = subprocess.run(
                ["gh", "api", endpoint],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=25,
            )
            if res.returncode == 0 and res.stdout.strip():
                return json.loads(res.stdout)
        except Exception:
            if attempt == 0:
                continue
    return None


def derive_ci_state(workflows: list, runs: list) -> str:
    if not workflows and not runs:
        return "none"
    if not runs:
        return "configured_no_runs"
    latest = runs[0]
    status = latest.get("status")
    conclusion = latest.get("conclusion")
    if status in ("in_progress", "queued", "waiting"):
        return "running"
    if conclusion == "success":
        return "passing"
    if conclusion in ("failure", "timed_out", "startup_failure"):
        return "failing"
    if conclusion in ("action_required", "cancelled", "skipped", "neutral"):
        return "warning"
    return "unknown"


def collect_unit(item):
    div, name, role = item
    meta = gh_get(f"repos/{OWNER}/{name}") or {}
    workflows_raw = gh_get(f"repos/{OWNER}/{name}/actions/workflows") or {}
    runs_raw = gh_get(f"repos/{OWNER}/{name}/actions/runs?per_page=3") or {}
    releases_raw = gh_get(f"repos/{OWNER}/{name}/releases?per_page=1") or []
    langs_raw = gh_get(f"repos/{OWNER}/{name}/languages") or {}

    workflows = [
        {
            "name": w.get("name"),
            "path": w.get("path"),
            "state": w.get("state"),
        }
        for w in workflows_raw.get("workflows", [])
    ]
    runs = [
        {
            "name": r.get("name"),
            "status": r.get("status"),
            "conclusion": r.get("conclusion"),
            "event": r.get("event"),
            "created_at": r.get("created_at"),
        }
        for r in runs_raw.get("workflow_runs", [])[:3]
    ]
    latest_release = (
        releases_raw[0].get("tag_name")
        if isinstance(releases_raw, list) and releases_raw
        else None
    )

    return {
        "division": div,
        "name": name,
        "role": role,
        "url": f"https://github.com/{OWNER}/{name}",
        "description": meta.get("description") or "",
        "language": meta.get("language") or "Multi",
        "languages": list(langs_raw.keys())[:5],
        "stars": meta.get("stargazers_count", 0),
        "forks": meta.get("forks_count", 0),
        "pushed_at": meta.get("pushed_at"),
        "default_branch": meta.get("default_branch", "main"),
        "workflow_count": len(workflows),
        "workflows": workflows,
        "recent_runs": runs,
        "ci_state": derive_ci_state(workflows, runs),
        "latest_release": latest_release,
    }


def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
        units = list(ex.map(collect_unit, INVENTORY))

    summary = {
        "total_units": len(units),
        "divisions": {
            "A": sum(1 for u in units if u["division"] == "A"),
            "B": sum(1 for u in units if u["division"] == "B"),
            "C": sum(1 for u in units if u["division"] == "C"),
        },
        "ci_counts": {
            "passing": sum(1 for u in units if u["ci_state"] == "passing"),
            "failing": sum(1 for u in units if u["ci_state"] == "failing"),
            "warning": sum(1 for u in units if u["ci_state"] == "warning"),
            "running": sum(1 for u in units if u["ci_state"] == "running"),
            "configured_no_runs": sum(1 for u in units if u["ci_state"] == "configured_no_runs"),
            "none": sum(1 for u in units if u["ci_state"] == "none"),
        },
        "total_workflows": sum(u["workflow_count"] for u in units),
    }

    payload = {
        "owner": OWNER,
        "generated_at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "summary": summary,
        "architectural_links": [
            {"source": s, "target": t, "relation": rel}
            for s, t, rel in ARCHITECTURAL_LINKS
        ],
        "units": units,
    }

    repo_root = Path(__file__).resolve().parent.parent
    out_path = repo_root / "assets" / "factory" / "factory-data.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"Wrote {out_path} ({len(units)} units, summary={summary['ci_counts']})")


if __name__ == "__main__":
    main()
