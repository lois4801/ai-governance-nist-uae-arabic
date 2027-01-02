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

## Multi-Language Implementations (TypeScript, Go, Java, C, C# / .NET 8 & SQLite SQL)

Alongside the primary Python package in `src/`, this repository includes native, zero-dependency domain implementations of **NIST AI RMF & UAE Bilingual Governance Scorer** under `implementations/` so engineering teams can adopt or benchmark the same core logic across polyglot stacks:

| Language / Runtime | Directory | Run / Verification Command |
| :--- | :--- | :--- |
| **TypeScript (Node 24)** | `implementations/typescript/` | `node --test implementations/typescript/index.test.ts` |
| **Go (1.21+)** | `implementations/go/` | `cd implementations/go && go test -v ./...` |
| **Java (21 LTS)** | `implementations/java/` | `cd implementations/java && javac CoreEngine.java CoreEngineTest.java && java CoreEngineTest` |
| **C (C11 / GCC)** | `implementations/c/` | `gcc -std=c11 -Wall -Wextra -Werror implementations/c/core.c implementations/c/test_core.c -lm -o /tmp/test_core && /tmp/test_core` |
| **C# / .NET 8 (xUnit)** | `implementations/csharp/` | `dotnet test implementations/csharp/CoreEngine.csproj` |
| **SQLite SQL** | `implementations/sql/` | `python3 -c "import sqlite3; c=sqlite3.connect(':memory:'); c.executescript(open('implementations/sql/schema.sql').read()); print('SQLite schema & seed OK')"` |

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
