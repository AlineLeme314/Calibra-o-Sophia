import { POST } from "../src/app/api/fraud/analyze/route";
import { Transaction } from "../src/types/fraud";

async function runBenchmark() {
  const transaction: Transaction = {
    id: "tx-bench",
    amount: 12000,
    currency: "BRL",
    senderId: "user-bench",
    receiverId: "user-target",
    timestamp: new Date(),
    type: "PIX",
  };

  const history: Transaction[] = Array.from({ length: 100 }, (_, i) => ({
    id: `tx-hist-${i}`,
    amount: 1000 + i,
    currency: "BRL",
    senderId: "user-bench",
    receiverId: `user-target-${i % 10}`,
    timestamp: new Date(Date.now() - i * 3600000),
    type: "PIX",
  }));

  const start = performance.now();
  const iterations = 100;

  console.log(`Starting benchmark for ${iterations} iterations with 100 history transactions each...`);

  for (let i = 0; i < iterations; i++) {
    const request = new Request("https://api.test/api/fraud/analyze", {
      method: "POST",
      body: JSON.stringify({ transaction, history }),
    });
    await POST(request);
  }

  const end = performance.now();
  const totalTime = end - start;
  const avgTime = totalTime / iterations;

  console.log(`Benchmark completed in ${totalTime.toFixed(2)}ms`);
  console.log(`Average time per analysis: ${avgTime.toFixed(2)}ms`);

  if (avgTime > 100) {
    console.error("Performance threshold exceeded (> 100ms per request)");
    process.exit(1);
  } else {
    console.log("Performance is within acceptable limits.");
  }
}

runBenchmark().catch(console.error);
