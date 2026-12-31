import json

import pytest

from ai_governance_nist_uae_arabic.bilingual import (
    detect_language,
    iban_is_valid,
    normalize_digits,
    redact_pii,
    verify_grounding,
)
from ai_governance_nist_uae_arabic.generator import sample_model_card, synthetic_dataset_hash
from ai_governance_nist_uae_arabic.model_card import build_model_card, export_json, export_markdown, release_recommendation
from ai_governance_nist_uae_arabic.risk import assess_nist_rmf, classify_eu_ai_act, evaluate_residency
from ai_governance_nist_uae_arabic.schemas import DriftMetrics, ModelCardInput, ResidencyRequest, UseCaseProfile



def test_model_card_contains_lineage_and_rollback():
    card = build_model_card(sample_model_card())
    assert card["data_sheet"]["dataset_sha256"] == synthetic_dataset_hash()
    assert card["model_card"]["rollback_history"][0]["to_version"] == "1.1.4"
    assert card["model_card"]["release_recommendation"] == "eligible-for-release"


def test_model_card_exports_markdown_and_json():
    card = sample_model_card()
    md = export_markdown(card)
    assert "# Model Card: bilingual-service-router (1.3.0)" in md
    assert "Rollback History" in md and "Known Failure Modes" in md
    parsed = json.loads(export_json(card))
    assert parsed["model_card"]["languages"] == ["en", "ar"]


def test_release_recommendation_blocks_significant_drift():
    base = sample_model_card()
    drifted = ModelCardInput(**{**base.__dict__, "drift": DriftMetrics(0.4, 0.2)})
    assert release_recommendation(drifted) == "rollback-or-block"



def test_nist_rmf_scores_four_functions_and_gaps():
    evidence = {c: True for fn in ("Govern", "Map", "Measure", "Manage") for c in ()}
    result = assess_nist_rmf({"ai_policy_documented": True})
    assert set(result["functions"]) == {"Govern", "Map", "Measure", "Manage"}
    assert result["maturity"] == "initial"
    assert "Manage: rollback_plan_tested" in result["gaps"]
    full = assess_nist_rmf({c: True for controls in __import__(
        "ai_governance_nist_uae_arabic.risk", fromlist=["NIST_CONTROLS"]).NIST_CONTROLS.values() for c in controls})
    assert full["overall_coverage"] == 1.0 and full["maturity"] == "complete"
    assert evidence == {}


def test_eu_ai_act_tiers():
    assert classify_eu_ai_act(UseCaseProfile("Ranker", "employment", "Ranks applicants"))["risk_tier"] == "High-Risk"
    assert classify_eu_ai_act(UseCaseProfile("Chat", "support", "Answers questions", interacts_with_people=True))["risk_tier"] == "Limited-Risk"
    assert classify_eu_ai_act(UseCaseProfile("Score", "civic", "Scores people", manipulative_or_social_scoring=True))["risk_tier"] == "Prohibited"
    assert classify_eu_ai_act(UseCaseProfile("Forecast", "operations", "Forecasts stock"))["risk_tier"] == "Minimal-Risk"


def test_canada_residency_pipeda():
    assert evaluate_residency(ResidencyRequest("CA", "ca-central-1"))["decision"] == "allow"
    blocked = evaluate_residency(ResidencyRequest("CA", "us-east-1"))
    assert blocked["decision"] == "block"
    assert "PIPEDA" in blocked["law"]
    assert evaluate_residency(ResidencyRequest("CA", "us-east-1", cross_border_safeguards=True))["decision"] == "allow-with-safeguards"


def test_uae_residency_pdpl():
    assert evaluate_residency(ResidencyRequest("AE", "me-central-1"))["decision"] == "allow"
    assert evaluate_residency(ResidencyRequest("AE", "uaenorth"))["in_region"] is True
    blocked = evaluate_residency(ResidencyRequest("AE", "eu-west-1"))
    assert blocked["decision"] == "block" and "PDPL" in blocked["law"]


def test_residency_requires_lawful_basis_and_known_region():
    assert evaluate_residency(ResidencyRequest("AE", "uaenorth", consent_or_contract_basis=False))["decision"] == "block"
    with pytest.raises(ValueError):
        evaluate_residency(ResidencyRequest("US", "us-east-1"))



def test_language_router_arabic_english_mixed():
    assert detect_language("مرحبا بكم في الخدمة")["route"] == "ar"
    assert detect_language("Welcome to the service")["route"] == "en"
    assert detect_language("Hello مرحبا بكم في الخدمة الجديدة")["route"] == "mixed"
    assert detect_language("مرحبا")["direction"] == "rtl"


def test_arabic_indic_digits_normalized():
    assert normalize_digits("٠٥٠١٢٣٤٥٦٧") == "0501234567"


def test_redacts_emirates_id_phones_email_iban():
    text = "Email jane.doe@example.com, ID 784-1990-1234567-1, UAE +971 50 123 4567, Canada (902) 555-0142, IBAN AE070331234567890123456"
    result = redact_pii(text)
    for placeholder in ("[EMAIL_REDACTED]", "[EMIRATES_ID_REDACTED]", "[UAE_PHONE_REDACTED]", "[CANADA_PHONE_REDACTED]", "[IBAN_REDACTED]"):
        assert placeholder in result["redacted_text"]
    assert "jane.doe" not in result["redacted_text"]
    assert "1234567" not in result["redacted_text"]


def test_redacts_arabic_text_with_arabic_indic_digits():
    result = redact_pii("رقم الهوية ٧٨٤-١٩٩٠-١٢٣٤٥٦٧-١ والهاتف ٠٥٠١٢٣٤٥٦٧")
    assert result["counts_by_kind"]["emirates_id"] == 1
    assert result["counts_by_kind"]["uae_phone"] == 1
    assert result["language"] == "ar"


def test_invalid_iban_not_redacted():
    assert iban_is_valid("AE070331234567890123456")
    assert not iban_is_valid("AE000331234567890123456")
    result = redact_pii("Reference AE000331234567890123456")
    assert "[IBAN_REDACTED]" not in result["redacted_text"]


def test_grounding_english_and_arabic():
    ok = verify_grounding("The branch opens at 9 am.", ["Our branch opens at 9 am on weekdays."])
    assert ok["grounded"] is True
    ar = verify_grounding("رسوم الخدمة 50 درهم.", ["رسوم الخدمة 50 درهم ويتم الدفع خلال 7 أيام."])
    assert ar["grounded"] is True


def test_grounding_flags_unsupported_numbers():
    bad = verify_grounding("Refunds are processed within 30 business days.", ["Refunds are processed within 5 business days."])
    assert bad["grounded"] is False
    assert bad["details"][0]["unsupported_numbers"] == ["30"]


