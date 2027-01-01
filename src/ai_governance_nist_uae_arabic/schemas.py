"""Typed contracts for model cards, risk classification, residency policy, and bilingual checks."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
import re

SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
NIST_FUNCTIONS = ("Govern", "Map", "Measure", "Manage")
EU_TIERS = ("Prohibited", "High-Risk", "Limited-Risk", "Minimal-Risk")


class SchemaError(ValueError):
    """Raised when a governance record fails validation."""


def _require_text(value: str, name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise SchemaError(f"{name} must be a non-empty string")
    return value.strip()


def _require_ratio(value: float, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise SchemaError(f"{name} must be a number between 0 and 1")
    if not 0.0 <= float(value) <= 1.0:
        raise SchemaError(f"{name} must be between 0 and 1, got {value}")
    return round(float(value), 4)


@dataclass(frozen=True)
class DriftMetrics:
    """Population Stability Index (PSI) and Kolmogorov-Smirnov (KS) drift statistics."""

    psi: float
    ks_statistic: float

    def __post_init__(self) -> None:
        if isinstance(self.psi, bool) or not isinstance(self.psi, (int, float)) or self.psi < 0:
            raise SchemaError("psi must be a non-negative number")
        _require_ratio(self.ks_statistic, "ks_statistic")

    @property
    def status(self) -> str:
        """clear-language drift band using common PSI thresholds."""
        if self.psi < 0.10:
            return "stable"
        if self.psi < 0.25:
            return "moderate-shift"
        return "significant-shift"


@dataclass(frozen=True)
class RollbackRecord:
    """One recorded rollback from a model version to an earlier version."""

    from_version: str
    to_version: str
    reason: str
    rolled_back_at: str

    def __post_init__(self) -> None:
        for name in ("from_version", "to_version", "reason", "rolled_back_at"):
            _require_text(getattr(self, name), name)
        if self.from_version == self.to_version:
            raise SchemaError("rollback must target a different version")


@dataclass(frozen=True)
class ModelCardInput:
    """Everything needed to generate a Model Card and Data Sheet."""

    model_name: str
    version: str
    owner: str
    intended_use: str
    dataset_name: str
    dataset_hash: str
    dataset_rows: int
    eval_pass_rate: float
    drift: DriftMetrics
    known_failure_modes: tuple[str, ...] = ()
    rollback_history: tuple[RollbackRecord, ...] = ()
    languages: tuple[str, ...] = ("en",)
    limitations: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        for name in ("model_name", "version", "owner", "intended_use", "dataset_name"):
            _require_text(getattr(self, name), name)
        if not isinstance(self.dataset_hash, str) or not SHA256_RE.match(self.dataset_hash):
            raise SchemaError("dataset_hash must be a lowercase 64-character SHA-256 hex digest")
        if isinstance(self.dataset_rows, bool) or not isinstance(self.dataset_rows, int) or self.dataset_rows <= 0:
            raise SchemaError("dataset_rows must be a positive integer")
        _require_ratio(self.eval_pass_rate, "eval_pass_rate")
        if not isinstance(self.drift, DriftMetrics):
            raise SchemaError("drift must be a DriftMetrics record")
        for lang in self.languages:
            if lang not in ("en", "ar"):
                raise SchemaError(f"unsupported language code {lang!r}; expected 'en' or 'ar'")


@dataclass(frozen=True)
class UseCaseProfile:
    """A described Artificial Intelligence (AI) use case for risk classification."""

    name: str
    domain: str
    description: str
    affects_fundamental_rights: bool = False
    interacts_with_people: bool = False
    generates_synthetic_media: bool = False
    manipulative_or_social_scoring: bool = False

    def __post_init__(self) -> None:
        for name in ("name", "domain", "description"):
            _require_text(getattr(self, name), name)


@dataclass(frozen=True)
class ResidencyRequest:
    """Where personal data belongs, where it is processed, and which safeguards exist."""

    data_subject_region: str
    processing_region: str
    contains_personal_data: bool = True
    consent_or_contract_basis: bool = True
    cross_border_safeguards: bool = False
    encrypted_at_rest: bool = True
    retention_days: int = 365

    def __post_init__(self) -> None:
        _require_text(self.data_subject_region, "data_subject_region")
        _require_text(self.processing_region, "processing_region")
        if isinstance(self.retention_days, bool) or not isinstance(self.retention_days, int) or self.retention_days <= 0:
            raise SchemaError("retention_days must be a positive integer")


@dataclass(frozen=True)
class RedactionFinding:
    """One detected Personal Information (PII) span, stored only in masked form."""

    kind: str
    masked: str
    start: int
    end: int


@dataclass
class GovernanceReport:
    """Combined governance result exported by the command-line interface."""

    model_card: dict = field(default_factory=dict)
    nist_rmf: dict = field(default_factory=dict)
    eu_ai_act: dict = field(default_factory=dict)
    residency: list = field(default_factory=list)
    bilingual_checks: list = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)
