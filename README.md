<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.svg">
  <img src="assets/hero-light.svg" alt="ai-governance-nist-uae-arabic — Artificial Intelligence governance, responsible AI, and bilingual Arabic and English compliance" width="1000">
</picture>

<br/>

![Python](https://img.shields.io/badge/python-3.10%2B-0F766E?style=flat-square)
![Data](https://img.shields.io/badge/data-100%25%20synthetic-115E59?style=flat-square)
![Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-134E4A?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-334155?style=flat-square)

<p>Artificial Intelligence (AI) governance and responsible AI reference implementation: automated <strong>Model Cards</strong> and <strong>Data Sheets</strong>, <strong>NIST AI Risk Management Framework (RMF)</strong> coverage, <strong>European Union (EU) AI Act</strong> risk tiers, Canadian <strong>Personal Information Protection and Electronic Documents Act (PIPEDA)</strong> and United Arab Emirates (UAE) <strong>Personal Data Protection Law (PDPL)</strong> data residency checks, and bilingual <strong>Arabic (ar) + English (en)</strong> routing, Personal Information (PII) redaction, and grounding verification.</p>

</div>

> [!IMPORTANT]
> Every record in this repository is synthetic. The policy checks are transparent engineering controls for review and demonstration. They are not legal advice and do not represent a compliance certification under any law.

## What Is This Repository For? (Plain-English Overview)

Before an AI system is released, reviewers want clear answers: Which model version is running, which data trained it, did it pass evaluation, is it drifting, what has failed before, and was it ever rolled back? They also ask whether the use case is high-risk, whether personal data stays in the right country, and whether Arabic-speaking users get the same privacy protection as English-speaking users.

**ai-governance-nist-uae-arabic** answers those questions with deterministic, testable code:

1. **Model Card and Data Sheet generator** records the model version, dataset SHA-256 hash, evaluation pass rate, Population Stability Index (PSI) and Kolmogorov-Smirnov (KS) drift metrics, known failure modes, limitations, and rollback history, then exports Markdown and JSON.
2. **NIST AI RMF assessment** scores evidence against the four functions: Govern, Map, Measure, and Manage, and lists every missing control.
3. **EU AI Act risk-tier classifier** assigns Prohibited, High-Risk, Limited-Risk, or Minimal-Risk and lists the obligations for that tier.
4. **Residency policy evaluator** checks Canadian data against Canadian regions (ca-central-1) and UAE data against UAE regions (me-central-1 and UAE North / uaenorth), requiring documented safeguards for cross-border processing.
5. **Bilingual router and PII redaction** detects Arabic, English, or mixed text, normalizes Arabic-Indic digits, and redacts Emirates ID numbers, UAE phone numbers, Canadian phone numbers, emails, and International Bank Account Numbers (IBANs) after a mod-97 validity check.
6. **Grounding verification** checks each English or Arabic answer sentence against approved sources and flags unsupported claims and invented numbers.

## Animated Governance Flow

<div align="center">
  <img src="assets/governance-arabic-flow.gif" alt="AI governance flow from model evidence to bilingual governance decision" width="850">
</div>

**Plain-English Explanation:** The animation follows one synthetic model review from left to right. Step 01 collects the model evidence: version, dataset fingerprint, evaluation score, drift, and rollback history. Step 02 turns that evidence into a Model Card and Data Sheet with a release recommendation. Step 03 scores the NIST AI RMF functions and assigns an EU AI Act risk tier. Step 04 checks whether personal data stays in Canada or the UAE, or needs documented cross-border safeguards. Step 05 routes Arabic and English messages and removes personal information such as Emirates ID numbers and phone numbers. Step 06 checks that each answer is supported by approved sources and writes the governance report. The moving dot shows which step is active.

## Governance Decisions Explained

| Check | Plain-English meaning | Output |
|---|---|---|
| Release recommendation | Is the model healthy enough to ship? | eligible-for-release, human-review-required, or rollback-or-block |
| NIST AI RMF coverage | How many governance controls have evidence? | Coverage per function, overall maturity, and gaps |
| EU AI Act tier | How risky is the use case under EU rules? | Prohibited, High-Risk, Limited-Risk, Minimal-Risk |
| Residency decision | Does personal data stay in the required country? | allow, allow-with-safeguards, or block |
| Language route | Which language pipeline should handle the text? | ar, en, mixed, or unknown, plus text direction |
| Grounding | Is every answer sentence supported by sources? | grounded yes/no, support score, unsupported numbers |

## Quick Start

~~~bash
pip install -e ".[dev]"
pytest -v --tb=short
python -m ai_governance_nist_uae_arabic model-card --format markdown
python -m ai_governance_nist_uae_arabic report --out reports
python -m ai_governance_nist_uae_arabic redact "اتصل على 0501234567"
~~~

## Repository Layout

| Path | Purpose |
|---|---|
| src/ai_governance_nist_uae_arabic/schemas.py | Typed contracts for model cards, drift, rollbacks, use cases, and residency requests |
| src/ai_governance_nist_uae_arabic/model_card.py | Model Card and Data Sheet generator with Markdown and JSON export |
| src/ai_governance_nist_uae_arabic/risk.py | NIST AI RMF scoring, EU AI Act tiering, PIPEDA and UAE PDPL residency evaluation |
| src/ai_governance_nist_uae_arabic/bilingual.py | Arabic / English routing, PII redaction, and grounding verification |
| src/ai_governance_nist_uae_arabic/generator.py | Deterministic synthetic fixtures |
| src/ai_governance_nist_uae_arabic/cli.py | Command-line interface and report exports |
| tests/ | Unit, engine, and integration tests |

## Design Decisions, Tradeoffs & Known Limitations

- **Standard library only:** keeps Continuous Integration (CI) fast and reproducible on Python 3.10 to 3.12.
- **Deterministic rules over model judgment:** governance decisions are explainable and repeatable, which makes them easy to audit.
- **Masked findings only:** redaction results store masked values, never the original personal information.
- **Known scope boundary:** residency and risk rules are simplified engineering policies. Real deployments must be reviewed by qualified legal and compliance teams.

## Scoped Pull Request History

| PR | Branch | Scope |
|---|---|---|
| #1 | feat/core-schemas | Typed governance contracts and schema unit tests |
| #2 | feat/core-engine | Model Cards, NIST AI RMF, EU AI Act, residency policy, bilingual routing, PII redaction, grounding |
| #3 | feat/cli-and-reporting | Command-line interface, Markdown and JSON reports, integration tests |
| #4 | docs/animated-readme-and-architecture | Dark/Light animated SVG hero banners, studio-grade animated GIF, and this README |
