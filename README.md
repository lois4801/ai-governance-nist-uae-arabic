<div align="center">

<img src="assets/hero-banner.svg" alt="ai-governance-nist-uae-arabic — Desert Alabaster & Royal Lapis" width="1000">

<br/>

[![CI](https://github.com/lois4801/ai-governance-nist-uae-arabic/actions/workflows/ci.yml/badge.svg?style=flat-square)](https://github.com/lois4801/ai-governance-nist-uae-arabic/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-FAF6EE?style=flat-square&labelColor=1C3D7A)
![Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-1E293B?style=flat-square)
![Tests](https://img.shields.io/badge/tests-23%20passing-10B981?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-334155?style=flat-square)

<p><strong>AI Governance: NIST RMF & UAE Arabic</strong> — NIST AI RMF 1.0 risk scoring, ISO/IEC 42001 control alignment, bilingual English/Arabic governance artifacts, and automated model cards.</p>

</div>

---

## 1. Architecture & Workflow Visuals

### Visual 1: Governance Arabic Flow

<div align="center">
  <img src="assets/governance-arabic-flow.gif" alt="ai-governance-nist-uae-arabic — Governance Arabic Flow" width="940">
</div>

**What this visual shows and why it matters:** Visualizes the governance pipeline from system intake through NIST AI RMF control scoring, UAE regulatory alignment, bilingual English/Arabic artifact generation, and executive model card sign-off.

---

## 2. Why This Matters

Enterprise AI deployments across North America and the UAE require verifiable risk registers, bias and transparency audits, and bilingual stakeholder documentation before production sign-off. This standalone toolkit automates NIST AI RMF control evaluation, bilingual English/Arabic governance summaries, and machine-readable model cards.

---

## 3. Module & Capability Matrix

| Module | Core Primitives | Guarantees & Failure Modes Handled |
| --- | --- | --- |
| `risk.py` | Risk assessment & NIST RMF evaluator | Maps AI systems across Govern, Map, Measure, and Manage functions with deterministic severity scoring |
| `bilingual.py` | English / Arabic governance formatter | Produces aligned bilingual executive summaries and compliance disclosures |
| `model_card.py` | Model card builder | Generates standardized model cards with intended use, limitations, and evaluation evidence |
| `generator.py / schemas.py` | Synthetic audit datasets & schemas | Deterministic synthetic scenarios for repeatable compliance CI gates |
| `cli.py` | ai-governance CLI | Runs full governance assessment and exports structured Markdown/JSON artifacts |

---

## 4. Quickstart & Runnable Walkthrough

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
ai-governance --help
```

---

## 5. Verification & Quality Summary

| Check | Status | Details |
| --- | --- | --- |
| Automated Test Suite | Passing (`23` tests) | Covers core paths, boundary conditions, failure/recovery, adversarial inputs, and CLI smoke tests |
| Visual Identity | Bespoke Luxury Theme | `Desert Alabaster & Royal Lapis` animated SVG hero (`assets/hero-banner.svg`) + animated workflow visual(s) |
| Runtime Footprint | `0 runtime` | Deterministic, local-first execution with reproducible seeds |
| Security & IP Hygiene | Verified (`0` leaks) | Zero secrets, zero private URLs, zero external credentials — see [`SECURITY.md`](SECURITY.md) |

---

## 6. Security & Scope Boundary

This repository is strictly a **standalone, synthetic open-source reference kit** designed for reproducible engineering verification, architecture evaluation, and CI testing. It contains **no production credentials, no private endpoints, and no proprietary application internals**. See [`SECURITY.md`](SECURITY.md) for responsible disclosure guidelines and [`LICENSE`](LICENSE) for MIT licensing terms.
---

## Multi-Language Proof Suite

This repository is part of a **37-repository polyglot open-source engineering suite** spanning 7 production languages and infrastructure stacks. Explore the full [AI Engineering Proof Hub](https://github.com/lois4801/ai-engineering-proof-hub) or jump directly to native flagship repositories:

| Language / Stack | Flagship Repository | Focus Area |
| :--- | :--- | :--- |
| **Python** | [ai-systems-engineering-capstone-kit](https://github.com/lois4801/ai-systems-engineering-capstone-kit) | Unified 6-role AI, ML, Gen AI, Agentic, SWE & FDE primitives |
| **TypeScript** | [ts-agentic-streaming-sdk-kit](https://github.com/lois4801/ts-agentic-streaming-sdk-kit) | SSE/NDJSON streaming, incremental PII redaction & HITL tool sandbox |
| **Go** | [go-ai-gateway-rate-limiter](https://github.com/lois4801/go-ai-gateway-rate-limiter) | Race-free sharded rate limiter, failover router & idempotency middleware |
| **Java 21** | [java-enterprise-ai-workflow-engine](https://github.com/lois4801/java-enterprise-ai-workflow-engine) | Immutable DAG Saga orchestrator, tenant RBAC & SHA-256 audit ledger |
| **C# / .NET 8** | [dotnet-ai-adapter-kit](https://github.com/lois4801/dotnet-ai-adapter-kit) | Enterprise .NET AI provider adapter, circuit breaker & escalation hooks |
| **SQL / dbt** | [sql-dbt-data-quality-kit](https://github.com/lois4801/sql-dbt-data-quality-kit) | ELT runner, data quality gates & dbt staging/mart schema tests |
| **Terraform HCL** | [multicloud-ai-terraform-iac](https://github.com/lois4801/multicloud-ai-terraform-iac) | Multi-cloud AI infrastructure, budget guardrails & policy-as-code |
