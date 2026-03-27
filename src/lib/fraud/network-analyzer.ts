import { Transaction, Account, Graph, Cycle } from "../../types/fraud";

export class NetworkAnalyzer {
  /**
   * BuildTransactionGraph(transactions: Transaction[]): Graph
   */
  buildTransactionGraph(transactions: Transaction[], accounts: Map<string, Account>): Graph {
    const graph: Graph = {
      nodes: accounts,
      edges: transactions.map(t => ({
        from: t.senderId,
        to: t.receiverId,
        amount: t.amount,
        timestamp: t.timestamp,
        transactionId: t.id
      }))
    };
    return graph;
  }

  /**
   * detectCircularPatterns(graph: Graph): Cycle[]
   */
  detectCircularPatterns(graph: Graph): Cycle[] {
    const cycles: Cycle[] = [];
    const adj = new Map<string, { to: string; amount: number; transactionId: string }[]>();

    for (const edge of graph.edges) {
      if (!adj.has(edge.from)) adj.set(edge.from, []);
      adj.get(edge.from)!.push({ to: edge.to, amount: edge.amount, transactionId: edge.transactionId });
    }

    const visited = new Set<string>();
    const stack = new Set<string>();
    const path: string[] = [];
    const amounts: number[] = [];

    const dfs = (u: string) => {
      visited.add(u);
      stack.add(u);
      path.push(u);

      const neighbors = adj.get(u) || [];
      for (const neighbor of neighbors) {
        if (stack.has(neighbor.to)) {
          // Cycle detected
          const cyclePath = path.slice(path.indexOf(neighbor.to));
          cyclePath.push(neighbor.to);
          const totalAmount = neighbor.amount; // Simplified for this implementation
          cycles.push({ path: cyclePath, totalAmount });
        } else if (!visited.has(neighbor.to)) {
          dfs(neighbor.to);
        }
      }

      stack.delete(u);
      path.pop();
    };

    for (const node of graph.nodes.keys()) {
      if (!visited.has(node)) {
        dfs(node);
      }
    }

    return cycles;
  }

  /**
   * findHubAccounts(graph: Graph): Account[]
   */
  findHubAccounts(graph: Graph): Account[] {
    const degreeMap = new Map<string, number>();
    for (const edge of graph.edges) {
      degreeMap.set(edge.from, (degreeMap.get(edge.from) || 0) + 1);
      degreeMap.set(edge.to, (degreeMap.get(edge.to) || 0) + 1);
    }

    const hubs: Account[] = [];
    for (const [id, degree] of degreeMap.entries()) {
      if (degree > 5) { // Arbitrary threshold for hub
        const account = graph.nodes.get(id);
        if (account) hubs.push(account);
      }
    }
    return hubs;
  }

  /**
   * calculateCentrality(graph: Graph, node: Account): number
   */
  calculateCentrality(graph: Graph, node: Account): number {
    let inDegree = 0;
    let outDegree = 0;

    for (const edge of graph.edges) {
      if (edge.from === node.id) outDegree++;
      if (edge.to === node.id) inDegree++;
    }

    const totalNodes = graph.nodes.size;
    if (totalNodes <= 1) return 0;

    return (inDegree + outDegree) / (totalNodes - 1);
  }
}
