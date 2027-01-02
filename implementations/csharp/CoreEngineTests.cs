using Xunit;

namespace AiGovernanceNistUae;

public sealed class CoreEngineTests
{
    [Fact]
    public void AllowsCleanPayload()
    {
        var res = CoreEngine.EvaluatePolicy("model_card=verified arabic_eval=passed hitl=enabled lineage=tracked");
        Assert.Equal("ALLOW", res.Decision);
        Assert.Equal(0, res.RiskScore);
    }

    [Fact]
    public void FlagsMediumRiskPayload()
    {
        var res = CoreEngine.EvaluatePolicy("model_card=verified arabic_eval=none hitl=enabled lineage=tracked");
        Assert.Equal("FLAG", res.Decision);
        Assert.NotEmpty(res.MatchedRules);
    }

    [Fact]
    public void BlocksHighRiskPayload()
    {
        var res = CoreEngine.EvaluatePolicy("model_card=missing hitl=disabled lineage=untracked");
        Assert.Equal("BLOCK", res.Decision);
        Assert.True(res.RiskScore >= CoreEngine.BlockThreshold);
    }

    [Fact]
    public void BlocksWhenBudgetExceeded()
    {
        var res = CoreEngine.EvaluatePolicy("model_card=verified arabic_eval=passed hitl=enabled lineage=tracked", CoreEngine.DefaultBudgetCap + 10.0);
        Assert.Equal("BLOCK", res.Decision);
        Assert.True(res.BudgetExceeded);
    }
}
