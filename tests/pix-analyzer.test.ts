import { expect, test, describe } from "bun:test";
import { PIXAnalyzer } from "../src/lib/fraud/pix-analyzer";
import { Transaction } from "../src/types/fraud";

describe("PIXAnalyzer", () => {
  const analyzer = new PIXAnalyzer();

  test("detectSplits should trigger for same amount to multiple recipients", () => {
    const timestamp = new Date();
    const history: Transaction[] = [
      { id: "1", amount: 1000, currency: "BRL", senderId: "user1", receiverId: "user2", timestamp: new Date(timestamp.getTime() - 1000), type: "PIX" },
      { id: "2", amount: 1000, currency: "BRL", senderId: "user1", receiverId: "user3", timestamp: new Date(timestamp.getTime() - 2000), type: "PIX" },
    ];
    const tx: Transaction = { id: "3", amount: 1000, currency: "BRL", senderId: "user1", receiverId: "user4", timestamp, type: "PIX" };

    const result = analyzer.detectSplits(tx, history);
    expect(result.triggered).toBe(true);
    expect(result.score).toBe(75);
  });

  test("detectChains should trigger for rapid inbound and outbound PIX", () => {
    const timestamp = new Date();
    const history: Transaction[] = [
      { id: "1", amount: 1500, currency: "BRL", senderId: "userX", receiverId: "user1", timestamp: new Date(timestamp.getTime() - 1000 * 60), type: "PIX" },
    ];
    const tx: Transaction = { id: "2", amount: 1500, currency: "BRL", senderId: "user1", receiverId: "userY", timestamp, type: "PIX" };

    const result = analyzer.detectChains(tx, history);
    expect(result.triggered).toBe(true);
    expect(result.score).toBe(85);
  });

  test("detectRoundAmounts should trigger for suspiciously round amounts", () => {
    const tx: Transaction = { id: "1", amount: 5000, currency: "BRL", senderId: "user1", receiverId: "user2", timestamp: new Date(), type: "PIX" };
    const result = analyzer.detectRoundAmounts(tx);
    expect(result.triggered).toBe(true);
  });

  test("detectUnusualHours should trigger for transactions at night window", () => {
    // 2AM-5AM BRT is 5AM-8AM UTC
    const nightTx: Transaction = { id: "1", amount: 100, currency: "BRL", senderId: "user1", receiverId: "user2", timestamp: new Date("2024-01-01T06:00:00Z"), type: "PIX" };
    const result = analyzer.detectUnusualHours(nightTx);
    expect(result.triggered).toBe(true);
    expect(result.score).toBe(50);
  });
});
