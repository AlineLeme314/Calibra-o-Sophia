import { Transaction, RuleResult, Account } from "../../types/fraud";

export class PLDRulesEngine {
  private readonly STRUCTURING_THRESHOLD = 10000; // BRL
  private readonly STRUCTURING_COUNT = 3;
  private readonly WINDOW_HOURS = 24;

  /**
   * Structuring detection (multiple transactions below threshold)
   */
  detectStructuring(transaction: Transaction, history: Transaction[]): RuleResult {
    const relevantHistory = history.filter(
      (t) =>
        t.senderId === transaction.senderId &&
        t.timestamp > new Date(transaction.timestamp.getTime() - this.WINDOW_HOURS * 60 * 60 * 1000)
    );

    const subThresholdCount = relevantHistory.filter(
      (t) => t.amount < this.STRUCTURING_THRESHOLD && t.amount > this.STRUCTURING_THRESHOLD * 0.8
    ).length;

    const triggered = subThresholdCount >= this.STRUCTURING_COUNT;
    return {
      ruleName: "Structuring Detection",
      triggered,
      score: triggered ? 80 : 0,
      details: triggered
        ? `Found ${subThresholdCount} transactions slightly below threshold within ${this.WINDOW_HOURS}h`
        : "No structuring pattern detected",
    };
  }

  /**
   * Layering detection (multi-hop fund transfers)
   */
  detectLayering(transaction: Transaction, history: Transaction[]): RuleResult {
    // Basic layering: Sender received funds recently and is now sending them out
    const incoming = history.filter(
      (t) =>
        t.receiverId === transaction.senderId &&
        t.timestamp < transaction.timestamp &&
        t.timestamp > new Date(transaction.timestamp.getTime() - 2 * 60 * 60 * 1000) // 2h window
    );

    const totalIncoming = incoming.reduce((sum, t) => sum + t.amount, 0);
    const triggered = totalIncoming >= transaction.amount * 0.9 && incoming.length > 0;

    return {
      ruleName: "Layering Detection",
      triggered,
      score: triggered ? 70 : 0,
      details: triggered
        ? `Transaction matches incoming funds of ${totalIncoming} within last 2h`
        : "No layering pattern detected",
    };
  }

  /**
   * Integration detection (cash to financial conversion)
   */
  detectIntegration(transaction: Transaction, history: Transaction[]): RuleResult {
    const isCashDeposit = transaction.type === 'CASH_DEPOSIT';
    const hasImmediateTransfer = history.some(
      (t) =>
        t.senderId === transaction.receiverId &&
        t.timestamp > transaction.timestamp &&
        t.timestamp < new Date(transaction.timestamp.getTime() + 1 * 60 * 60 * 1000)
    );

    const triggered = isCashDeposit && hasImmediateTransfer;
    return {
      ruleName: "Integration Detection",
      triggered,
      score: triggered ? 90 : 0,
      details: triggered
        ? "Cash deposit followed by immediate transfer detected"
        : "No integration pattern detected",
    };
  }

  /**
   * Unusual transaction patterns (time, amount, frequency)
   */
  detectUnusualPatterns(transaction: Transaction, history: Transaction[]): RuleResult {
    const userHistory = history.filter(t => t.senderId === transaction.senderId);
    if (userHistory.length < 5) {
       return { ruleName: "Unusual Patterns", triggered: false, score: 0, details: "Insufficient history" };
    }

    const avgAmount = userHistory.reduce((sum, t) => sum + t.amount, 0) / userHistory.length;
    const triggered = transaction.amount > avgAmount * 5;

    return {
      ruleName: "Unusual Patterns",
      triggered,
      score: triggered ? 60 : 0,
      details: triggered
        ? `Transaction amount is ${Math.round(transaction.amount / avgAmount)}x higher than user average`
        : "Transaction matches historical patterns",
    };
  }

  /**
   * High-risk jurisdictions screening
   */
  screenJurisdiction(transaction: Transaction, senderAccount: Account, receiverAccount: Account): RuleResult {
    const triggered = !!(senderAccount.isHighRiskJurisdiction || receiverAccount.isHighRiskJurisdiction);
    return {
      ruleName: "High-Risk Jurisdiction",
      triggered,
      score: triggered ? 100 : 0,
      details: triggered
        ? `Involved account from high-risk jurisdiction: ${senderAccount.isHighRiskJurisdiction ? 'Sender' : 'Receiver'}`
        : "All jurisdictions are low risk",
    };
  }

  runAll(transaction: Transaction, history: Transaction[], senderAccount: Account, receiverAccount: Account): RuleResult[] {
    return [
      this.detectStructuring(transaction, history),
      this.detectLayering(transaction, history),
      this.detectIntegration(transaction, history),
      this.detectUnusualPatterns(transaction, history),
      this.screenJurisdiction(transaction, senderAccount, receiverAccount),
    ];
  }
}
