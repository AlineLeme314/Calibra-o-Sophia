import { PLDRulesEngine } from "@/lib/fraud/pld-rules";
import { PIXAnalyzer } from "@/lib/fraud/pix-analyzer";
import { NetworkAnalyzer } from "@/lib/fraud/network-analyzer";
import { CompositeRiskScore } from "@/lib/fraud/risk-scorer";
import { Transaction, Account, AnalysisResponse, RuleResult } from "@/types/fraud";

export async function POST(req: Request) {
  const body = (await req.json()) as any;
  const transaction: Transaction = {
    ...body.transaction,
    timestamp: new Date(body.transaction.timestamp),
  };
  const history: Transaction[] = (body.history || []).map((t: any) => ({
    ...t,
    timestamp: new Date(t.timestamp),
  }));

  const pldEngine = new PLDRulesEngine();
  const pixAnalyzer = new PIXAnalyzer();
  const networkAnalyzer = new NetworkAnalyzer();
  const riskScorer = new CompositeRiskScore();

  const senderAccount: Account = body.senderAccount || { id: transaction.senderId };
  const receiverAccount: Account = body.receiverAccount || { id: transaction.receiverId };

  // Collect rules from all engines
  let triggeredRules: RuleResult[] = [];

  triggeredRules = triggeredRules.concat(pldEngine.runAll(transaction, history, senderAccount, receiverAccount));
  triggeredRules = triggeredRules.concat(pixAnalyzer.analyze(transaction, history));

  // Network checks
  const allTx = [...history, transaction];
  const allAccounts = new Map<string, Account>();
  allAccounts.set(senderAccount.id, senderAccount);
  allAccounts.set(receiverAccount.id, receiverAccount);
  const graph = networkAnalyzer.buildTransactionGraph(allTx, allAccounts);
  const cycles = networkAnalyzer.detectCircularPatterns(graph);

  if (cycles.length > 0) {
    triggeredRules.push({
      ruleName: "Circular Pattern Detection",
      triggered: true,
      score: 95,
      details: `Detected ${cycles.length} circular transaction patterns`
    });
  }

  // Final scoring
  let baseScore = riskScorer.combineRuleScores(triggeredRules);
  let finalScore = riskScorer.applyHistoricalBehavior(baseScore, history);
  const riskLevel = riskScorer.categorize(finalScore);
  const recommendations = riskScorer.getRecommendations(finalScore, triggeredRules);

  const response: AnalysisResponse = {
    riskScore: Math.round(finalScore),
    riskLevel,
    triggeredRules: triggeredRules.filter(r => r.triggered),
    recommendations
  };

  return new Response(JSON.stringify(response), {
    headers: { "Content-Type": "application/json" },
  });
}
