import { Transaction, RuleResult } from "../../types/fraud";

export class PIXAnalyzer {
  /**
   * Detect PIX splits (same amount to multiple recipients)
   */
  detectSplits(transaction: Transaction, history: Transaction[]): RuleResult {
    const recentSplits = history.filter(
      (t) =>
        t.senderId === transaction.senderId &&
        t.amount === transaction.amount &&
        t.receiverId !== transaction.receiverId &&
        t.timestamp > new Date(transaction.timestamp.getTime() - 15 * 60 * 1000) // 15 min window
    );

    const triggered = recentSplits.length >= 2;
    return {
      ruleName: "PIX Split Detection",
      triggered,
      score: triggered ? 75 : 0,
      details: triggered
        ? `Detected ${recentSplits.length + 1} transactions with same amount to different recipients`
        : "No split pattern detected",
    };
  }

  /**
   * Detect rapid PIX chains (A→B→C in short time)
   */
  detectChains(transaction: Transaction, history: Transaction[]): RuleResult {
    const incomingToSender = history.filter(
      (t) =>
        t.receiverId === transaction.senderId &&
        t.timestamp < transaction.timestamp &&
        t.timestamp > new Date(transaction.timestamp.getTime() - 10 * 60 * 1000) // 10 min window
    );

    const triggered = incomingToSender.length > 0;
    return {
      ruleName: "PIX Chain Detection",
      triggered,
      score: triggered ? 85 : 0,
      details: triggered
        ? `Rapid movement detected: Sender received PIX from ${incomingToSender[0].senderId} and sent it out within 10 min`
        : "No rapid chain detected",
    };
  }

  /**
   * Detect round amounts suggesting structuring
   */
  detectRoundAmounts(transaction: Transaction): RuleResult {
    const amount = transaction.amount;
    const isRound = amount > 100 && (amount % 100 === 0 || amount % 50 === 0);

    return {
      ruleName: "Round Amount Detection",
      triggered: isRound,
      score: isRound ? 40 : 0,
      details: isRound
        ? `Amount ${amount} is suspiciously round`
        : "Amount is not exceptionally round",
    };
  }

  /**
   * Detect unusual hours (2AM-5AM transactions)
   */
  detectUnusualHours(transaction: Transaction): RuleResult {
    const hour = transaction.timestamp.getUTCHours();
    const isUnusual = hour >= 5 && hour <= 8; // Adjusting for Brazil (UTC-3), 2AM-5AM is 5AM-8AM UTC

    return {
      ruleName: "Unusual Hours Detection",
      triggered: isUnusual,
      score: isUnusual ? 50 : 0,
      details: isUnusual
        ? `Transaction at ${hour-3}:00 BRT (Night window)`
        : "Transaction within normal business hours",
    };
  }

  /**
   * Detect new recipient patterns
   */
  detectNewRecipient(transaction: Transaction): RuleResult {
    const isFirstTime = transaction.metadata?.isFirstTransactionWithRecipient === true;

    return {
      ruleName: "New Recipient Detection",
      triggered: isFirstTime,
      score: isFirstTime ? 30 : 0,
      details: isFirstTime
        ? "First transaction with this recipient"
        : "Recipient has previous transaction history",
    };
  }

  analyze(transaction: Transaction, history: Transaction[]): RuleResult[] {
    if (transaction.type !== 'PIX') return [];

    return [
      this.detectSplits(transaction, history),
      this.detectChains(transaction, history),
      this.detectRoundAmounts(transaction),
      this.detectUnusualHours(transaction),
      this.detectNewRecipient(transaction),
    ];
  }
}
