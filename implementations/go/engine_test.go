package aigovernance

import "testing"

func TestEvaluatePolicyAllow(t *testing.T) {
	res := EvaluatePolicy("model_card=verified arabic_eval=passed hitl=enabled lineage=tracked", 0, DefaultBudgetCap, nil)
	if res.Decision != "ALLOW" || res.RiskScore != 0 {
		t.Fatalf("expected ALLOW with score 0, got %+v", res)
	}
}

func TestEvaluatePolicyFlag(t *testing.T) {
	res := EvaluatePolicy("model_card=verified arabic_eval=none hitl=enabled lineage=tracked", 0, DefaultBudgetCap, nil)
	if res.Decision != "FLAG" || len(res.MatchedRules) == 0 {
		t.Fatalf("expected FLAG with matches, got %+v", res)
	}
}

func TestEvaluatePolicyBlock(t *testing.T) {
	res := EvaluatePolicy("model_card=missing hitl=disabled lineage=untracked", 0, DefaultBudgetCap, nil)
	if res.Decision != "BLOCK" || res.RiskScore < BlockThreshold {
		t.Fatalf("expected BLOCK, got %+v", res)
	}
}

func TestEvaluatePolicyBudgetKillSwitch(t *testing.T) {
	res := EvaluatePolicy("model_card=verified arabic_eval=passed hitl=enabled lineage=tracked", DefaultBudgetCap+10, DefaultBudgetCap, nil)
	if res.Decision != "BLOCK" || !res.BudgetExceeded {
		t.Fatalf("expected budget kill-switch BLOCK, got %+v", res)
	}
}
