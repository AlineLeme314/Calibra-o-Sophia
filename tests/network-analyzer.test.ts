import { expect, test, describe } from "bun:test";
import { NetworkAnalyzer } from "../src/lib/fraud/network-analyzer";
import { Transaction, Account } from "../src/types/fraud";

describe("NetworkAnalyzer", () => {
  const analyzer = new NetworkAnalyzer();
  const accounts = new Map<string, Account>();
  accounts.set("A", { id: "A" });
  accounts.set("B", { id: "B" });
  accounts.set("C", { id: "C" });

  const transactions: Transaction[] = [
    { id: "1", senderId: "A", receiverId: "B", amount: 100, currency: "BRL", timestamp: new Date(), type: "TRANSFER" },
    { id: "2", senderId: "B", receiverId: "C", amount: 100, currency: "BRL", timestamp: new Date(), type: "TRANSFER" },
    { id: "3", senderId: "C", receiverId: "A", amount: 100, currency: "BRL", timestamp: new Date(), type: "TRANSFER" },
  ];

  test("buildTransactionGraph should map edges correctly", () => {
    const graph = analyzer.buildTransactionGraph(transactions, accounts);
    expect(graph.edges.length).toBe(3);
    expect(graph.edges[0].from).toBe("A");
    expect(graph.edges[0].to).toBe("B");
  });

  test("detectCircularPatterns should find a 3-node cycle", () => {
    const graph = analyzer.buildTransactionGraph(transactions, accounts);
    const cycles = analyzer.detectCircularPatterns(graph);
    expect(cycles.length).toBeGreaterThan(0);
    expect(cycles[0].path).toContain("A");
    expect(cycles[0].path).toContain("B");
    expect(cycles[0].path).toContain("C");
  });

  test("calculateCentrality should return relative importance", () => {
    const graph = analyzer.buildTransactionGraph(transactions, accounts);
    const nodeA = accounts.get("A")!;
    const centrality = analyzer.calculateCentrality(graph, nodeA);
    // 1 in-edge, 1 out-edge. degree = 2. nodes = 3. centrality = 2 / (3-1) = 1.0
    expect(centrality).toBe(1.0);
  });
});
