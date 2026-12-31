"""Deterministic synthetic governance fixtures (no real people, employers, or client data)."""

from __future__ import annotations

import hashlib

from .schemas import DriftMetrics, ModelCardInput, ResidencyRequest, RollbackRecord, UseCaseProfile

SYNTHETIC_DATASET_ROWS = [
    {"id": 1, "lang": "en", "text": "Synthetic support ticket about a billing question."},
    {"id": 2, "lang": "ar", "text": "تذكرة دعم اصطناعية حول سؤال عن الفاتورة."},
    {"id": 3, "lang": "en", "text": "Synthetic request to update a mailing address."},
    {"id": 4, "lang": "ar", "text": "طلب اصطناعي لتحديث عنوان المراسلة."},
]


def synthetic_dataset_hash() -> str:
    """SHA-256 hash of the synthetic dataset rows."""
    blob = "\n".join(f"{r['id']}|{r['lang']}|{r['text']}" for r in SYNTHETIC_DATASET_ROWS)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()


def sample_model_card() -> ModelCardInput:
    return ModelCardInput(
        model_name="bilingual-service-router",
        version="1.3.0",
        owner="Responsible AI Review Board (synthetic)",
        intended_use="Route and answer English and Arabic customer-service questions using approved sources.",
        dataset_name="synthetic-bilingual-service-eval",
        dataset_hash=synthetic_dataset_hash(),
        dataset_rows=len(SYNTHETIC_DATASET_ROWS),
        eval_pass_rate=0.94,
        drift=DriftMetrics(psi=0.07, ks_statistic=0.05),
        known_failure_modes=(
            "Mixed Arabic-English sentences can be routed to the wrong language pipeline.",
            "Arabic-Indic digits were missed by an earlier Personal Information (PII) pattern.",
        ),
        rollback_history=(
            RollbackRecord(
                from_version="1.2.0",
                to_version="1.1.4",
                reason="Arabic evaluation pass rate dropped below the release gate.",
                rolled_back_at="2026-11-18T14:05:00-04:00",
            ),
        ),
        languages=("en", "ar"),
        limitations=("Evaluated on synthetic data only.", "Not a substitute for legal review."),
    )


def sample_nist_evidence() -> dict[str, bool]:
    return {
        "ai_policy_documented": True,
        "roles_and_accountability_assigned": True,
        "risk_tolerance_defined": True,
        "intended_use_documented": True,
        "stakeholders_identified": True,
        "data_lineage_mapped": True,
        "evaluation_metrics_recorded": True,
        "drift_monitored": True,
        "failure_modes_recorded": True,
        "rollback_plan_tested": True,
        "incident_response_defined": False,
        "human_oversight_assigned": True,
    }


def sample_use_cases() -> list[UseCaseProfile]:
    return [
        UseCaseProfile("Resume screening ranker", "employment", "Ranks job applicants for interview shortlists."),
        UseCaseProfile(
            "Bilingual service chatbot", "customer_service",
            "Answers English and Arabic questions.", interacts_with_people=True,
        ),
        UseCaseProfile("Social score engine", "public_services", "Scores citizens by behavior.",
                       manipulative_or_social_scoring=True),
        UseCaseProfile("Inventory demand forecast", "operations", "Forecasts warehouse stock levels."),
    ]


def sample_residency_requests() -> list[ResidencyRequest]:
    return [
        ResidencyRequest("CA", "ca-central-1"),
        ResidencyRequest("CA", "us-east-1"),
        ResidencyRequest("AE", "me-central-1"),
        ResidencyRequest("AE", "uaenorth"),
        ResidencyRequest("AE", "eu-west-1", cross_border_safeguards=True),
    ]


SYNTHETIC_MESSAGES = [
    {
        "id": "m1",
        "text": "Please email me at sara.sample@example.com or call +971 50 123 4567.",
        "sources": ["Customers can reach support by email or phone."],
        "answer": "Customers can reach support by email or phone.",
    },
    {
        "id": "m2",
        "text": "رقم الهوية ٧٨٤-١٩٩٠-١٢٣٤٥٦٧-١ والهاتف ٠٥٠١٢٣٤٥٦٧",
        "sources": ["رسوم الخدمة 50 درهم ويتم الدفع خلال 7 أيام."],
        "answer": "رسوم الخدمة 50 درهم.",
    },
    {
        "id": "m3",
        "text": "My IBAN is AE070331234567890123456 and my number is (902) 555-0142.",
        "sources": ["Refunds are processed within 5 business days."],
        "answer": "Refunds are processed within 30 business days.",
    },
]
