import { expect, test, describe } from "bun:test";
import { PLDRulesEngine } from "../src/lib/fraud/pld-rules";
import { Transaction, Account } from "../src/types/fraud";

describe("PLDRulesEngine", () => {
  const engine = new PLDRulesEngine();
  const sender: Account = { id: "user1" };
  const receiver: Account = { id: "user2" };

  test("detectStructuring should trigger for multiple transactions just below threshold", () => {
    const timestamp = new Date();
    const history: Transaction[] = [
      { id: "1", amount: 9000, currency: "BRL", senderId: "user1", receiverId: "user3", timestamp: new Date(timestamp.getTime() - 1000), type: "TRANSFER" },
      { id: "2", amount: 8500, currency: "BRL", senderId: "user1", receiverId: "user4", timestamp: new Date(timestamp.getTime() - 2000), type: "TRANSFER" },
      { id: "3", amount: 8200, currency: "BRL", senderId: "user1", receiverId: "user5", timestamp: new Date(timestamp.getTime() - 3000), type: "TRANSFER" },
    ];
    const tx: Transaction = { id: "4", amount: 8800, currency: "BRL", senderId: "user1", receiverId: "user2", timestamp, type: "TRANSFER" };

    const result = engine.detectStructuring(tx, history);
    expect(result.triggered).toBe(true);
    expect(result.score).toBe(80);
  });

  test("detectLayering should trigger for immediate re-transfer", () => {
    const timestamp = new Date();
    const history: Transaction[] = [
      { id: "1", amount: 5000, currency: "BRL", senderId: "user3", receiverId: "user1", timestamp: new Date(timestamp.getTime() - 1000 * 60), type: "TRANSFER" },
    ];
    const tx: Transaction = { id: "2", amount: 4900, currency: "BRL", senderId: "user1", receiverId: "user2", timestamp, type: "TRANSFER" };

    const result = engine.detectLayering(tx, history);
    expect(result.triggered).toBe(true);
  });

  test("screenJurisdiction should trigger for high risk sender", () => {
    const highRiskSender: Account = { id: "user1", isHighRiskJurisdiction: true };
    const result = engine.screenJurisdiction({} as any, highRiskSender, receiver);
    expect(result.triggered).toBe(true);
    expect(result.score).toBe(100);
  });
});
