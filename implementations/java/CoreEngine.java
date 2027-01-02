// NIST AI RMF & UAE Bilingual Governance Scorer — Java 21 Reference Implementation (ai-governance-nist-uae-arabic)
import java.util.*;

public final class CoreEngine {
    public record PolicyRule(String id, String token, int weight, String mask) {}
    public record PolicyEvaluation(String decision, int riskScore, List<String> matchedRules, String sanitizedText, boolean budgetExceeded) {}

    public static final int BLOCK_THRESHOLD = 60;
    public static final int FLAG_THRESHOLD = 30;
    public static final double DEFAULT_BUDGET_CAP = 100.0;

    public static final List<PolicyRule> DEFAULT_RULES = List.of(
        new PolicyRule("missing_model_card", "model_card=missing", 40, "[GAP_GOVERN]"),
        new PolicyRule("unverified_arabic_eval", "arabic_eval=none", 35, "[GAP_MEASURE]"),
        new PolicyRule("no_human_override", "hitl=disabled", 60, "[CRITICAL_MANAGE]"),
        new PolicyRule("unlogged_data_lineage", "lineage=untracked", 30, "[GAP_MAP]")
    );

    public static PolicyEvaluation evaluatePolicy(String input, double spendUsd, double budgetCapUsd) {
        String lower = input.toLowerCase(Locale.ROOT);
        int risk = 0;
        List<String> matched = new ArrayList<>();
        String sanitized = input;

        for (PolicyRule r : DEFAULT_RULES) {
            if (lower.contains(r.token().toLowerCase(Locale.ROOT))) {
                risk += r.weight();
                matched.add(r.id());
                sanitized = sanitized.replaceAll("(?i)" + java.util.regex.Pattern.quote(r.token()), r.mask());
            }
        }

        boolean budgetExceeded = spendUsd > budgetCapUsd;
        if (budgetExceeded) {
            risk += BLOCK_THRESHOLD;
            matched.add("budget_cap_exceeded");
        }

        String decision = risk >= BLOCK_THRESHOLD ? "BLOCK" : (risk >= FLAG_THRESHOLD ? "FLAG" : "ALLOW");
        return new PolicyEvaluation(decision, risk, List.copyOf(matched), sanitized, budgetExceeded);
    }
}
