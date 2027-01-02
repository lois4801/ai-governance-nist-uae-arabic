// NIST AI RMF & UAE Bilingual Governance Scorer — C# / .NET 8 Reference Implementation (ai-governance-nist-uae-arabic)
using System.Text.RegularExpressions;

namespace AiGovernanceNistUae;

public sealed record PolicyRule(string Id, string Token, int Weight, string Mask);
public sealed record PolicyEvaluation(string Decision, int RiskScore, IReadOnlyList<string> MatchedRules, string SanitizedText, bool BudgetExceeded);

public static class CoreEngine
{
    public const int BlockThreshold = 60;
    public const int FlagThreshold = 30;
    public const double DefaultBudgetCap = 100.0;

    public static readonly IReadOnlyList<PolicyRule> DefaultRules = new[]
    {
        new PolicyRule("missing_model_card", "model_card=missing", 40, "[GAP_GOVERN]"),
        new PolicyRule("unverified_arabic_eval", "arabic_eval=none", 35, "[GAP_MEASURE]"),
        new PolicyRule("no_human_override", "hitl=disabled", 60, "[CRITICAL_MANAGE]"),
        new PolicyRule("unlogged_data_lineage", "lineage=untracked", 30, "[GAP_MAP]")
    };

    public static PolicyEvaluation EvaluatePolicy(string input, double spendUsd = 0.0, double budgetCapUsd = DefaultBudgetCap)
    {
        var lower = input.ToLowerInvariant();
        var risk = 0;
        var matched = new List<string>();
        var sanitized = input;

        foreach (var rule in DefaultRules)
        {
            if (lower.Contains(rule.Token.ToLowerInvariant(), StringComparison.Ordinal))
            {
                risk += rule.Weight;
                matched.Add(rule.Id);
                sanitized = Regex.Replace(sanitized, Regex.Escape(rule.Token), rule.Mask, RegexOptions.IgnoreCase);
            }
        }

        var budgetExceeded = spendUsd > budgetCapUsd;
        if (budgetExceeded)
        {
            risk += BlockThreshold;
            matched.Add("budget_cap_exceeded");
        }

        var decision = risk >= BlockThreshold ? "BLOCK" : risk >= FlagThreshold ? "FLAG" : "ALLOW";
        return new PolicyEvaluation(decision, risk, matched, sanitized, budgetExceeded);
    }
}
