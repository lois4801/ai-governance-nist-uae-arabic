// NIST AI RMF & UAE Bilingual Governance Scorer — TypeScript Reference Implementation (ai-governance-nist-uae-arabic)

export interface PolicyRule {
  id: string;
  token: string;
  weight: number;
  mask: string;
}

export interface PolicyEvaluation {
  decision: "ALLOW" | "FLAG" | "BLOCK";
  riskScore: number;
  matchedRules: string[];
  sanitizedText: string;
  budgetExceeded: boolean;
}

export const DEFAULT_RULES: readonly PolicyRule[] = [
  {
    "id": "missing_model_card",
    "token": "model_card=missing",
    "weight": 40,
    "mask": "[GAP_GOVERN]"
  },
  {
    "id": "unverified_arabic_eval",
    "token": "arabic_eval=none",
    "weight": 35,
    "mask": "[GAP_MEASURE]"
  },
  {
    "id": "no_human_override",
    "token": "hitl=disabled",
    "weight": 60,
    "mask": "[CRITICAL_MANAGE]"
  },
  {
    "id": "unlogged_data_lineage",
    "token": "lineage=untracked",
    "weight": 30,
    "mask": "[GAP_MAP]"
  }
];

export const BLOCK_THRESHOLD = 60;
export const FLAG_THRESHOLD = 30;
export const DEFAULT_BUDGET_CAP = 100.0;

export function evaluatePolicy(
  input: string,
  spendUsd = 0,
  budgetCapUsd = DEFAULT_BUDGET_CAP,
  rules: readonly PolicyRule[] = DEFAULT_RULES,
): PolicyEvaluation {
  const lower = input.toLowerCase();
  let riskScore = 0;
  const matchedRules: string[] = [];
  let sanitizedText = input;

  for (const rule of rules) {
    if (lower.includes(rule.token.toLowerCase())) {
      riskScore += rule.weight;
      matchedRules.push(rule.id);
      sanitizedText = sanitizedText.split(rule.token).join(rule.mask);
      if (sanitizedText === input) {
        const idx = sanitizedText.toLowerCase().indexOf(rule.token.toLowerCase());
        if (idx >= 0) sanitizedText = sanitizedText.slice(0, idx) + rule.mask + sanitizedText.slice(idx + rule.token.length);
      }
    }
  }

  const budgetExceeded = spendUsd > budgetCapUsd;
  if (budgetExceeded) {
    riskScore += BLOCK_THRESHOLD;
    matchedRules.push("budget_cap_exceeded");
  }

  const decision: "ALLOW" | "FLAG" | "BLOCK" =
    riskScore >= BLOCK_THRESHOLD ? "BLOCK" : riskScore >= FLAG_THRESHOLD ? "FLAG" : "ALLOW";

  return { decision, riskScore, matchedRules, sanitizedText, budgetExceeded };
}
