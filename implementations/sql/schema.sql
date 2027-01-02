-- NIST AI RMF & UAE Bilingual Governance Scorer — SQLite Schema & Synthetic Audit Seed (ai-governance-nist-uae-arabic)
CREATE TABLE IF NOT EXISTS governance_control_audits (
    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
    system_id TEXT NOT NULL,
    rmf_function TEXT NOT NULL,
    risk_score INTEGER NOT NULL,
    decision TEXT NOT NULL CHECK (decision IN ('ALLOW', 'FLAG', 'BLOCK')),
    spend_usd REAL NOT NULL DEFAULT 0.0,
    created_at TEXT NOT NULL
);

INSERT INTO governance_control_audits (system_id, rmf_function, risk_score, decision, spend_usd, created_at) VALUES
('rec-001', 'compliant', 0, 'ALLOW', 0.42, '2027-01-01T10:00:00Z'),
('rec-002', 'missing_model_card', 30, 'FLAG', 1.15, '2027-01-01T10:05:00Z'),
('rec-003', 'unverified_arabic_eval', 75, 'BLOCK', 2.10, '2027-01-01T10:12:00Z'),
('rec-004', 'missing_model_card', 65, 'BLOCK', 0.95, '2027-01-01T10:20:00Z');
