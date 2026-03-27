import { RuleResult, Transaction, RiskLevel } from "../../types/fraud";

export class CompositeRiskScore {
  private readonly LOW_THRESHOLD = 30;
  private readonly MEDIUM_THRESHOLD = 70;

  /**
   * combineRuleScores(rules: RuleResult[]): number
   */
  combineRuleScores(rules: RuleResult[]): number {
    const triggeredRules = rules.filter(r => r.triggered);
    if (triggeredRules.length === 0) return 0;

    // Use a non-linear combination to favor higher scores
    const scores = triggeredRules.map(r => r.score);
    const maxScore = Math.max(...scores);
    const avgScore = scores.reduce((a, b) => a + b, 0) / scores.length;

    // Final score is a weighted average of max and avg
    const combined = maxScore * 0.7 + avgScore * 0.3;
    return Math.min(100, combined);
  }

  /**
   * applyHistoricalBehavior(score: number, history: Transaction[]): number
   */
  applyHistoricalBehavior(score: number, history: Transaction[]): number {
    if (history.length > 50) {
      // Trust established user, reduce score slightly
      return score * 0.9;
    } else if (history.length < 5) {
      // New user, increase risk
      return Math.min(100, score * 1.2);
    }
    return score;
  }

  /**
   * categorize(score: number): RiskLevel
   */
  categorize(score: number): RiskLevel {
    if (score < this.LOW_THRESHOLD) return 'low';
    if (score < this.MEDIUM_THRESHOLD) return 'medium';
    if (score < 90) return 'high';
    return 'critical';
  }

  getRecommendations(score: number, triggeredRules: RuleResult[]): string[] {
    const recommendations: string[] = [];
    const level = this.categorize(score);

    if (level === 'critical') {
      recommendations.push("Block transaction immediately");
      recommendations.push("Suspend account for manual review");
      recommendations.push("Report to COAF if pattern persists");
    } else if (level === 'high') {
      recommendations.push("Request additional MFA/Verification");
      recommendations.push("Flag for compliance review");
    } else if (level === 'medium') {
      recommendations.push("Monitor subsequent transactions closely");
    } else {
      recommendations.push("Approve transaction");
    }

    return recommendations;
  }
}
