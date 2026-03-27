import { expect, test, describe } from "bun:test";
import { POST } from "../src/app/api/fraud/analyze/route";
import { Transaction, AnalysisResponse } from "../src/types/fraud";

describe("Fraud Analysis API Integration", () => {
  test("POST /api/fraud/analyze should return a response with risk score", async () => {
    const transaction: Transaction = {
      id: "tx1",
      amount: 10000,
      currency: "BRL",
      senderId: "user1",
      receiverId: "user2",
      timestamp: new Date(),
      type: "PIX",
      metadata: { isFirstTransactionWithRecipient: true }
    };

    // Low activity history
    const history: Transaction[] = [];

    const request = new Request("https://api.test/api/fraud/analyze", {
      method: "POST",
      body: JSON.stringify({ transaction, history }),
    });

    const response = await POST(request);
    expect(response.status).toBe(200);

    const data = (await response.json()) as AnalysisResponse;
    expect(data.riskScore).toBeDefined();
    expect(data.riskLevel).toBeDefined();
    expect(data.triggeredRules.length).toBeGreaterThan(0);
  });

  test("API should detect high risk for unusual jurisdiction", async () => {
    const transaction: Transaction = {
      id: "tx2",
      amount: 500,
      currency: "BRL",
      senderId: "user1",
      receiverId: "user2",
      timestamp: new Date(),
      type: "TRANSFER"
    };

    const senderAccount = { id: "user1", isHighRiskJurisdiction: true };

    const request = new Request("https://api.test/api/fraud/analyze", {
      method: "POST",
      body: JSON.stringify({ transaction, senderAccount }),
    });

    const response = await POST(request);
    const data = (await response.json()) as AnalysisResponse;
    expect(data.riskLevel).toBe("critical");
    expect(data.triggeredRules.some(r => r.ruleName === "High-Risk Jurisdiction")).toBe(true);
  });
});
