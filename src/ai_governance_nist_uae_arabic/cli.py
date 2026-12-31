"""Command-line interface and governance report exports."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from .bilingual import detect_language, redact_pii, verify_grounding
from .generator import (
    SYNTHETIC_MESSAGES,
    sample_model_card,
    sample_nist_evidence,
    sample_residency_requests,
    sample_use_cases,
)
from .model_card import build_model_card, export_json, export_markdown
from .risk import assess_nist_rmf, classify_eu_ai_act, evaluate_residency
from .schemas import GovernanceReport


def run_governance_suite() -> GovernanceReport:
    """Run every governance check on the synthetic fixtures."""
    report = GovernanceReport()
    report.model_card = build_model_card(sample_model_card())
    report.nist_rmf = assess_nist_rmf(sample_nist_evidence())
    report.eu_ai_act = {"classifications": [classify_eu_ai_act(u) for u in sample_use_cases()]}
    report.residency = [evaluate_residency(r) for r in sample_residency_requests()]
    for msg in SYNTHETIC_MESSAGES:
        redaction = redact_pii(msg["text"])
        grounding = verify_grounding(msg["answer"], msg["sources"])
        report.bilingual_checks.append({
            "id": msg["id"],
            "language_route": detect_language(msg["text"]),
            "redacted_text": redaction["redacted_text"],
            "pii_counts": redaction["counts_by_kind"],
            "grounding": {k: grounding[k] for k in ("grounded", "grounded_ratio", "sentences_checked")},
        })
    return report


def render_markdown_report(report: GovernanceReport) -> str:
    mc = report.model_card["model_card"]
    lines = [
        "# AI Governance Report (Synthetic)",
        "",
        f"- **Model:** {mc['model_name']} {mc['version']}",
        f"- **Release recommendation:** {mc['release_recommendation']}",
        f"- **NIST AI Risk Management Framework (RMF) coverage:** {report.nist_rmf['overall_coverage']:.0%} "
        f"({report.nist_rmf['maturity']})",
        "",
        "## European Union (EU) AI Act Risk Tiers",
        "",
        "| Use case | Tier |",
        "| --- | --- |",
    ]
    lines += [f"| {c['use_case']} | {c['risk_tier']} |" for c in report.eu_ai_act["classifications"]]
    lines += ["", "## Data Residency Decisions", "", "| Subject region | Processing region | Decision |", "| --- | --- | --- |"]
    lines += [f"| {r['data_subject_region']} | {r['processing_region']} | {r['decision']} |" for r in report.residency]
    lines += ["", "## Bilingual Arabic and English Checks", "", "| Message | Route | Redacted text | Grounded |", "| --- | --- | --- | --- |"]
    lines += [
        f"| {b['id']} | {b['language_route']['route']} | {b['redacted_text']} | {'yes' if b['grounding']['grounded'] else 'no'} |"
        for b in report.bilingual_checks
    ]
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ai-governance",
        description="Generate synthetic AI governance model cards, risk tiers, residency decisions, and bilingual checks.",
    )
    sub = parser.add_subparsers(dest="command")
    card = sub.add_parser("model-card", help="Export the synthetic Model Card and Data Sheet")
    card.add_argument("--format", choices=("markdown", "json"), default="markdown")
    report_cmd = sub.add_parser("report", help="Run the full governance suite and export reports")
    report_cmd.add_argument("--out", default="reports", help="Output directory")
    redact = sub.add_parser("redact", help="Detect language and redact Personal Information (PII) in text")
    redact.add_argument("text")
    args = parser.parse_args(argv)

    if args.command == "model-card":
        sys.stdout.write(export_json(sample_model_card()) if args.format == "json" else export_markdown(sample_model_card()))
        return 0
    if args.command == "redact":
        result = redact_pii(args.text)
        result["language_route"] = detect_language(args.text)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    if args.command == "report":
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        report = run_governance_suite()
        (out / "governance_report.json").write_text(
            json.dumps(report.to_dict(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        (out / "governance_report.md").write_text(render_markdown_report(report), encoding="utf-8")
        (out / "model_card.md").write_text(export_markdown(sample_model_card()), encoding="utf-8")
        print(f"Wrote governance_report.json, governance_report.md, and model_card.md to {out}")
        return 0
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
