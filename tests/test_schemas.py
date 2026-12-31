
import pytest

from ai_governance_nist_uae_arabic.schemas import DriftMetrics, ModelCardInput, SchemaError



def test_dataset_hash_must_be_sha256():
    with pytest.raises(SchemaError):
        ModelCardInput("m", "1.0", "owner", "use", "data", "not-a-hash", 10, 0.9, DriftMetrics(0.01, 0.01))


def test_eval_pass_rate_bounds():
    with pytest.raises(SchemaError):
        ModelCardInput("m", "1.0", "owner", "use", "data", "a" * 64, 10, 1.5, DriftMetrics(0.01, 0.01))


def test_drift_status_bands():
    assert DriftMetrics(0.05, 0.02).status == "stable"
    assert DriftMetrics(0.15, 0.02).status == "moderate-shift"
    assert DriftMetrics(0.30, 0.02).status == "significant-shift"


def test_unsupported_language_rejected():
    with pytest.raises(SchemaError):
        ModelCardInput("m", "1.0", "owner", "use", "data", "a" * 64, 10, 0.9, DriftMetrics(0.01, 0.01), languages=("fr",))


