"""Automated Model Card and Data Sheet generator with Markdown and JSON export."""

from __future__ import annotations

from dataclasses import asdict
import json

from .schemas import ModelCardInput

RELEASE_GATE_MIN_PASS_RATE = 0.90
TICK = chr(96)


def release_recommendation(card: ModelCardInput) -> str:
    """Recommend release, review, or rollback from evaluation and drift evidence."""
    if card.eval_pass_rate < 0.80 or card.drift.status == "significant-shift":
        return "rollback-or-block"
    if card.eval_pass_rate < RELEASE_GATE_MIN_PASS_RATE or card.drift.status == "moderate-shift":
        return "human-review-required"
    return "eligible-for-release"


def build_model_card(card: ModelCardInput) -> dict:
    """Build a structured Model Card and Data Sheet dictionary."""
    return {
        "model_card": {
            "model_name": card.model_name,
            "version": card.version,
            "owner": card.owner,
            "intended_use": card.intended_use,
            "languages": list(card.languages),
            "evaluation": {
                "eval_pass_rate": card.eval_pass_rate,
                "release_gate_minimum": RELEASE_GATE_MIN_PASS_RATE,
                "meets_release_gate": card.eval_pass_rate >= RELEASE_GATE_MIN_PASS_RATE,
            },
            "drift": {
                "population_stability_index": card.drift.psi,
                "kolmogorov_smirnov_statistic": card.drift.ks_statistic,
                "status": card.drift.status,
            },
            "known_failure_modes": list(card.known_failure_modes),
            "limitations": list(card.limitations),
            "rollback_history": [asdict(r) for r in card.rollback_history],
            "release_recommendation": release_recommendation(card),
        },
        "data_sheet": {
            "dataset_name": card.dataset_name,
            "dataset_sha256": card.dataset_hash,
            "row_count": card.dataset_rows,
            "languages": list(card.languages),
            "lineage_note": "The dataset hash pins the exact training or evaluation data used for this version.",
        },
    }


def export_json(card: ModelCardInput) -> str:
    """Export the Model Card and Data Sheet as indented JSON."""
    return json.dumps(build_model_card(card), indent=2, ensure_ascii=False)


def export_markdown(card: ModelCardInput) -> str:
    """Export the Model Card and Data Sheet as Markdown."""
    data = build_model_card(card)
    mc, ds = data["model_card"], data["data_sheet"]
    code = TICK + ds["dataset_sha256"] + TICK
    lines = [
        f"# Model Card: {mc['model_name']} ({mc['version']})",
        "",
        f"- **Owner:** {mc['owner']}",
        f"- **Intended use:** {mc['intended_use']}",
        f"- **Languages:** {', '.join(mc['languages'])}",
        f"- **Evaluation pass rate:** {mc['evaluation']['eval_pass_rate']:.2%} "
        f"(release gate minimum {mc['evaluation']['release_gate_minimum']:.0%})",
        f"- **Population Stability Index (PSI):** {mc['drift']['population_stability_index']} ({mc['drift']['status']})",
        f"- **Kolmogorov-Smirnov (KS) statistic:** {mc['drift']['kolmogorov_smirnov_statistic']}",
        f"- **Release recommendation:** {mc['release_recommendation']}",
        "",
        "## Data Sheet",
        "",
        f"- **Dataset:** {ds['dataset_name']}",
        f"- **Dataset SHA-256 hash:** {code}",
        f"- **Row count:** {ds['row_count']}",
        "",
        "## Known Failure Modes",
        "",
    ]
    lines += [f"- {m}" for m in mc["known_failure_modes"]] or ["- None recorded"]
    lines += ["", "## Limitations", ""]
    lines += [f"- {m}" for m in mc["limitations"]] or ["- None recorded"]
    lines += ["", "## Rollback History", ""]
    if mc["rollback_history"]:
        lines += ["| From | To | Reason | When |", "| --- | --- | --- | --- |"]
        lines += [
            f"| {r['from_version']} | {r['to_version']} | {r['reason']} | {r['rolled_back_at']} |"
            for r in mc["rollback_history"]
        ]
    else:
        lines.append("- No rollbacks recorded")
    return "\n".join(lines) + "\n"
