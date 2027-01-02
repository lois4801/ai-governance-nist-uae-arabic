import test from "node:test";
import assert from "node:assert/strict";
import { evaluatePolicy, DEFAULT_BUDGET_CAP } from "./index.ts";

test("allows clean compliant payload", () => {
  const res = evaluatePolicy("model_card=verified arabic_eval=passed hitl=enabled lineage=tracked", 0);
  assert.equal(res.decision, "ALLOW");
  assert.equal(res.riskScore, 0);
  assert.equal(res.matchedRules.length, 0);
});

test("flags medium-risk payload and masks finding", () => {
  const res = evaluatePolicy("model_card=verified arabic_eval=none hitl=enabled lineage=tracked", 0);
  assert.equal(res.decision, "FLAG");
  assert.ok(res.matchedRules.length >= 1);
  assert.notEqual(res.sanitizedText, "model_card=verified arabic_eval=none hitl=enabled lineage=tracked");
});

test("blocks high-risk payload with multiple violations", () => {
  const res = evaluatePolicy("model_card=missing hitl=disabled lineage=untracked", 0);
  assert.equal(res.decision, "BLOCK");
  assert.ok(res.riskScore >= 60);
  assert.ok(res.matchedRules.length >= 1);
});

test("blocks when FinOps budget cap is exceeded", () => {
  const res = evaluatePolicy("model_card=verified arabic_eval=passed hitl=enabled lineage=tracked", DEFAULT_BUDGET_CAP + 10);
  assert.equal(res.decision, "BLOCK");
  assert.equal(res.budgetExceeded, true);
  assert.ok(res.matchedRules.includes("budget_cap_exceeded"));
});
