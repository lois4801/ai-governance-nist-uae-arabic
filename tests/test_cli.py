import json


from ai_governance_nist_uae_arabic.cli import main, run_governance_suite



def test_cli_model_card_json(capsys):
    assert main(["model-card", "--format", "json"]) == 0
    assert json.loads(capsys.readouterr().out)["model_card"]["version"] == "1.3.0"


def test_cli_report_writes_exports(tmp_path):
    assert main(["report", "--out", str(tmp_path)]) == 0
    data = json.loads((tmp_path / "governance_report.json").read_text(encoding="utf-8"))
    assert len(data["residency"]) == 5
    assert (tmp_path / "governance_report.md").exists()
    assert (tmp_path / "model_card.md").exists()
    suite = run_governance_suite()
    assert suite.bilingual_checks[2]["grounding"]["grounded"] is False


def test_cli_redact(capsys):
    assert main(["redact", "اتصل على 0501234567"]) == 0
    out = json.loads(capsys.readouterr().out)
    assert "[UAE_PHONE_REDACTED]" in out["redacted_text"]
