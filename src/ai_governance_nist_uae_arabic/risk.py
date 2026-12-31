"""NIST AI RMF coverage, EU AI Act risk tiering, and PIPEDA / UAE PDPL residency checks."""

from __future__ import annotations

from .schemas import NIST_FUNCTIONS, ResidencyRequest, UseCaseProfile

# Region codes that keep data inside each jurisdiction.
CANADA_REGIONS = frozenset({"ca-central-1", "ca-west-1", "canadacentral", "canadaeast"})
UAE_REGIONS = frozenset({"me-central-1", "uaenorth", "uaecentral"})

NIST_CONTROLS: dict[str, tuple[str, ...]] = {
    "Govern": ("ai_policy_documented", "roles_and_accountability_assigned", "risk_tolerance_defined"),
    "Map": ("intended_use_documented", "stakeholders_identified", "data_lineage_mapped"),
    "Measure": ("evaluation_metrics_recorded", "drift_monitored", "failure_modes_recorded"),
    "Manage": ("rollback_plan_tested", "incident_response_defined", "human_oversight_assigned"),
}

HIGH_RISK_DOMAINS = frozenset({
    "employment", "credit_scoring", "education", "critical_infrastructure",
    "biometric_identification", "law_enforcement", "migration", "justice",
    "essential_services", "insurance_pricing",
})

TIER_OBLIGATIONS = {
    "Prohibited": ("Do not deploy; the practice is banned under the EU AI Act.",),
    "High-Risk": (
        "Maintain a risk management system and data governance controls.",
        "Keep technical documentation and automatic event logs.",
        "Ensure human oversight and register the system before deployment.",
    ),
    "Limited-Risk": ("Disclose to users that they are interacting with an AI system or synthetic media.",),
    "Minimal-Risk": ("No mandatory obligations; voluntary codes of conduct are encouraged.",),
}


def assess_nist_rmf(evidence: dict[str, bool]) -> dict:
    """Score evidence against the four NIST AI Risk Management Framework (RMF) functions."""
    functions = {}
    gaps: list[str] = []
    total_met = 0
    total = 0
    for fn in NIST_FUNCTIONS:
        controls = NIST_CONTROLS[fn]
        met = [c for c in controls if evidence.get(c) is True]
        missing = [c for c in controls if evidence.get(c) is not True]
        gaps += [f"{fn}: {c}" for c in missing]
        total_met += len(met)
        total += len(controls)
        functions[fn] = {
            "controls_met": len(met),
            "controls_total": len(controls),
            "missing": missing,
            "coverage": round(len(met) / len(controls), 4),
        }
    coverage = round(total_met / total, 4)
    if coverage == 1.0:
        maturity = "complete"
    elif coverage >= 0.75:
        maturity = "substantial"
    elif coverage >= 0.5:
        maturity = "partial"
    else:
        maturity = "initial"
    return {
        "framework": "NIST AI Risk Management Framework (RMF) 1.0",
        "functions": functions,
        "overall_coverage": coverage,
        "maturity": maturity,
        "gaps": gaps,
    }


def classify_eu_ai_act(profile: UseCaseProfile) -> dict:
    """Classify a use case into a European Union (EU) AI Act risk tier."""
    domain = profile.domain.strip().lower().replace(" ", "_").replace("-", "_")
    reasons: list[str] = []
    if profile.manipulative_or_social_scoring:
        tier = "Prohibited"
        reasons.append("Manipulative techniques or social scoring are prohibited practices.")
    elif domain in HIGH_RISK_DOMAINS or profile.affects_fundamental_rights:
        tier = "High-Risk"
        reasons.append(
            f"Domain '{domain}' is listed in Annex III high-risk areas."
            if domain in HIGH_RISK_DOMAINS
            else "The use case can affect fundamental rights."
        )
    elif profile.interacts_with_people or profile.generates_synthetic_media:
        tier = "Limited-Risk"
        reasons.append("Users interact with an AI system or receive synthetic content, so transparency duties apply.")
    else:
        tier = "Minimal-Risk"
        reasons.append("No prohibited, high-risk, or transparency trigger was identified.")
    return {
        "use_case": profile.name,
        "domain": domain,
        "risk_tier": tier,
        "reasons": reasons,
        "obligations": list(TIER_OBLIGATIONS[tier]),
    }


def evaluate_residency(request: ResidencyRequest) -> dict:
    """Evaluate Canadian PIPEDA and UAE PDPL / data residency expectations."""
    subject = request.data_subject_region.strip().upper()
    region = request.processing_region.strip().lower()
    findings: list[str] = []

    if subject in ("CA", "CANADA"):
        law = "Canadian Personal Information Protection and Electronic Documents Act (PIPEDA)"
        in_region = region in CANADA_REGIONS
        preferred = "ca-central-1"
    elif subject in ("AE", "UAE"):
        law = "United Arab Emirates (UAE) Personal Data Protection Law (PDPL), Federal Decree-Law No. 45 of 2021"
        in_region = region in UAE_REGIONS
        preferred = "me-central-1 or uaenorth (UAE North)"
    else:
        raise ValueError(f"unsupported data_subject_region {request.data_subject_region!r}; expected CA or AE")

    decision = "allow"
    if not request.contains_personal_data:
        findings.append("No personal data is processed; residency rules do not restrict this workload.")
    elif in_region:
        findings.append(f"Processing region '{region}' keeps personal data inside the {subject} jurisdiction.")
    elif request.cross_border_safeguards:
        decision = "allow-with-safeguards"
        findings.append(
            f"Processing region '{region}' is outside {subject}; documented cross-border safeguards are required and present."
        )
    else:
        decision = "block"
        findings.append(
            f"Processing region '{region}' is outside {subject} and no cross-border safeguards are documented. "
            f"Preferred in-region hosting: {preferred}."
        )

    if request.contains_personal_data and not request.consent_or_contract_basis:
        decision = "block"
        findings.append("No consent or contractual basis is recorded for processing personal data.")
    if request.contains_personal_data and not request.encrypted_at_rest:
        if decision == "allow":
            decision = "allow-with-safeguards"
        findings.append("Personal data is not encrypted at rest; add encryption as a safeguard.")
    if request.retention_days > 730:
        findings.append("Retention exceeds 730 days; confirm the retention period is limited to the stated purpose.")

    return {
        "law": law,
        "data_subject_region": subject,
        "processing_region": region,
        "in_region": in_region,
        "decision": decision,
        "findings": findings,
        "scope_note": "Technical policy evaluation for engineering review; not legal advice or a compliance certification.",
    }
