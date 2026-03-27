import { expect, test, describe } from "bun:test";
import { CompositeRiskScore } from "../src/lib/fraud/risk-scorer";
import { RuleResult } from "../src/types/fraud";

describe("CompositeRiskScore", () => {
  const scorer = new CompositeRiskScore();

  test("combineRuleScores should give higher weight to highest rule", () => {
    const rules: RuleResult[] = [
      { ruleName: "Rule 1", triggered: true, score: 80, details: "" },
      { ruleName: "Rule 2", triggered: true, score: 20, details: "" },
    ];
    const score = scorer.combineRuleScores(rules);
    // (80 * 0.7) + (50 * 0.3) = 56 + 15 = 71
    expect(score).toBe(71);
  });

  test("applyHistoricalBehavior should reduce risk for trusted users", () => {
    const history: any[] = Array(60).fill({});
    const score = 100;
    const final = scorer.applyHistoricalBehavior(score, history);
    expect(final).toBe(90);
  });

  test("applyHistoricalBehavior should increase risk for new users", () => {
    const history: any[] = Array(2).fill({});
    const score = 50;
    const final = scorer.applyHistoricalBehavior(score, history);
    expect(final).toBe(60);
  });

  test("categorize should map correctly", () => {
    expect(scorer.categorize(10)).toBe("low");
    expect(scorer.categorize(50)).toBe("medium");
    expect(scorer.categorize(80)).toBe("high");
    expect(scorer.categorize(95)).toBe("critical");
  });
});
