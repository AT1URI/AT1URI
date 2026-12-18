<div align="center">

<img src="./assets/factory/factory.svg" width="100%" alt="AT1URI Living Engineering Factory — 32 Autonomous Production Units across 3 Engineering Divisions"/>

</div>

<details>
<summary><b>TELEMETRY MANIFEST // 32 PRODUCTION UNITS • 80 WORKFLOWS • 14 PASSING / 7 FAILING / 2 WARN / 9 NO-CI</b></summary>

> **Telemetry Honesty Notice:** Status LEDs and workflow badges reflect real GitHub Actions API state at snapshot `2026-12-18T07:57:26Z`. Particle motion inside `factory.svg` represents continuous ambient system activity, not live workflow execution.

### Division A — Infrastructure Foundry (Cloud, Kubernetes, IaC & Distributed Systems)

| Unit | Role | Language | Workflows | Latest CI State |
| :--- | :--- | :--- | :--- | :--- |
| [**target-reconciliation-service**](https://github.com/AT1URI/target-reconciliation-service) | K8s Reliability Control Plane | `Go` | 1 | ![CI](https://github.com/AT1URI/target-reconciliation-service/actions/workflows/ci.yml/badge.svg) (Failing) |
| [**Eks-Slo-Platform**](https://github.com/AT1URI/Eks-Slo-Platform) | AWS EKS 3-Tier SLO Platform | `JavaScript` | 2 | ![CI](https://github.com/AT1URI/Eks-Slo-Platform/actions/workflows/ci.yaml/badge.svg) (Passing) |
| [**Privatelink-Serverless-api**](https://github.com/AT1URI/Privatelink-Serverless-api) | Zero-Egress PrivateLink API | `JavaScript` | 1 | ![CI](https://github.com/AT1URI/Privatelink-Serverless-api/actions/workflows/ci.yaml/badge.svg) (Passing) |
| [**Terraform-aws-ecs-blue-green**](https://github.com/AT1URI/Terraform-aws-ecs-blue-green) | ECS Canary Blue/Green IaC | `HCL` | 1 | ![CI](https://github.com/AT1URI/Terraform-aws-ecs-blue-green/actions/workflows/ci.yml/badge.svg) (Passing) |
| [**Terraform-Org-Governance**](https://github.com/AT1URI/Terraform-Org-Governance) | AWS Orgs Governance IaC | `HCL` | 0 | None |
| [**Sagemaker-Vision-MLops**](https://github.com/AT1URI/Sagemaker-Vision-MLops) | SageMaker Vision MLOps | `HCL` | 1 | ![CI](https://github.com/AT1URI/Sagemaker-Vision-MLops/actions/workflows/ci.yml/badge.svg) (Passing) |
| [**RouteKernel**](https://github.com/AT1URI/RouteKernel) | Edge Reverse Proxy & TLS | `Python` | 1 | ![CI](https://github.com/AT1URI/RouteKernel/actions/workflows/validate.yml/badge.svg) (Failing) |
| [**DevPlatform**](https://github.com/AT1URI/DevPlatform) | AI-Native Delivery Control Plane | `Go` | 2 | ![CI](https://github.com/AT1URI/DevPlatform/actions/workflows/ci.yml/badge.svg) (Failing) |

### Division B — Intelligence Laboratory (AI Engineering, LLM Evaluation, Agents & MCP)

| Unit | Role | Language | Workflows | Latest CI State |
| :--- | :--- | :--- | :--- | :--- |
| [**LLM-Hallucination-Detector**](https://github.com/AT1URI/LLM-Hallucination-Detector) | Sub-ms Fact Verification | `Go` | 3 | ![CI](https://github.com/AT1URI/LLM-Hallucination-Detector/actions/workflows/ci.yml/badge.svg) (Passing) |
| [**RAG-Attest**](https://github.com/AT1URI/RAG-Attest) | Zig Edge RAG Attestation | `TypeScript` | 0 | None |
| [**mcp-authz-proxy**](https://github.com/AT1URI/mcp-authz-proxy) | MCP Zero-Trust Authz Proxy | `Go` | 3 | ![CI](https://github.com/AT1URI/mcp-authz-proxy/actions/workflows/ci.yml/badge.svg) (Failing) |
| [**Eval-Boundary-Controller**](https://github.com/AT1URI/Eval-Boundary-Controller) | Rust Blast-Radius Eval Gate | `Rust` | 1 | ![CI](https://github.com/AT1URI/Eval-Boundary-Controller/actions/workflows/eval-boundary-controller.yaml/badge.svg) (Passing) |
| [**Model-Lens**](https://github.com/AT1URI/Model-Lens) | LLM & Agent Observability | `TypeScript` | 1 | ![CI](https://github.com/AT1URI/Model-Lens/actions/workflows/dependabot-updates/badge.svg) (Passing) |
| [**PromptTestKit**](https://github.com/AT1URI/PromptTestKit) | Prompt Regression Gates | `Python` | 1 | ![CI](https://github.com/AT1URI/PromptTestKit/actions/workflows/ci.yml/badge.svg) (Passing) |
| [**EvalCore**](https://github.com/AT1URI/EvalCore) | LLM Quality Engineering | `Python` | 8 | ![CI](https://github.com/AT1URI/EvalCore/actions/workflows/ci.yaml/badge.svg) (Passing) |
| [**Agentcore-Architecture-Harness**](https://github.com/AT1URI/Agentcore-Architecture-Harness) | Bedrock AgentCore Architect | `TypeScript` | 0 | None |
| [**DiffMind**](https://github.com/AT1URI/DiffMind) | AI PR Intelligence & Review | `Python` | 11 | ![CI](https://github.com/AT1URI/DiffMind/actions/workflows/build-and-test.yaml/badge.svg) (Passing) |
| [**Runloop**](https://github.com/AT1URI/Runloop) | Autonomous SWE Workflows | `Python` | 1 | ![CI](https://github.com/AT1URI/Runloop/actions/workflows/dependabot-updates/badge.svg) (Failing) |
| [**Mcp-Server-Atlas**](https://github.com/AT1URI/Mcp-Server-Atlas) | 591-Server MCP Directory | `Python` | 10 | ![CI](https://github.com/AT1URI/Mcp-Server-Atlas/actions/workflows/auto-merge.yml/badge.svg) (Passing) |
| [**Token-Tariff**](https://github.com/AT1URI/Token-Tariff) | Claude Token Spend Auditor | `Python` | 5 | ![CI](https://github.com/AT1URI/Token-Tariff/actions/workflows/ci.yml/badge.svg) (Failing) |
| [**Aevora**](https://github.com/AT1URI/Aevora) | Autonomous Web Action Agent | `Python` | 9 | ![CI](https://github.com/AT1URI/Aevora/actions/workflows/claude.yml/badge.svg) (Passing) |
| [**GraphForge**](https://github.com/AT1URI/GraphForge) | Stateful Agent Playground | `Jupyter Notebook` | 0 | None |

### Division C — Systems Research Laboratory (Systems, Benchmarking, Geospatial & CV)

| Unit | Role | Language | Workflows | Latest CI State |
| :--- | :--- | :--- | :--- | :--- |
| [**Oriel**](https://github.com/AT1URI/Oriel) | Rust Semantic Search Engine | `Rust` | 0 | Failing |
| [**CoreMach9**](https://github.com/AT1URI/CoreMach9) | C++ Drogon HTTP Perf Lab | `C++` | 0 | None |
| [**LoadMach9**](https://github.com/AT1URI/LoadMach9) | Node.js Load Benchmark Lab | `JavaScript` | 0 | None |
| [**FrameworkFaceoff**](https://github.com/AT1URI/FrameworkFaceoff) | Cross-Framework Benchmark | `C#` | 6 | ![CI](https://github.com/AT1URI/FrameworkFaceoff/actions/workflows/benchmark-pr.yml/badge.svg) (Configured (No Runs)) |
| [**Synoptic**](https://github.com/AT1URI/Synoptic) | Geospatial Intelligence | `JavaScript` | 1 | ![CI](https://github.com/AT1URI/Synoptic/actions/workflows/ci.yml/badge.svg) (Warn / Skipped) |
| [**Orbiscope**](https://github.com/AT1URI/Orbiscope) | Terrain Image Geolocation | `Python` | 0 | None |
| [**EDWIN**](https://github.com/AT1URI/EDWIN) | Vision & Swarm OSINT | `Python` | 4 | ![CI](https://github.com/AT1URI/EDWIN/actions/workflows/ci.yml/badge.svg) (Passing) |
| [**BackSeat**](https://github.com/AT1URI/BackSeat) | ADAS Perception & Control | `Python` | 6 | ![CI](https://github.com/AT1URI/BackSeat/actions/workflows/auto_pr_review.yaml/badge.svg) (Warn / Skipped) |
| [**NeuroMirror**](https://github.com/AT1URI/NeuroMirror) | WebGL 60FPS Neural X-Ray | `HTML` | 1 | ![CI](https://github.com/AT1URI/NeuroMirror/actions/workflows/pages-build-deployment/badge.svg) (Passing) |
| [**SnapVanish**](https://github.com/AT1URI/SnapVanish) | Gesture Webcam CV Effects | `Python` | 0 | None |

</details>
