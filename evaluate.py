
import json
import time
from agent import investigate

test_queries = [
    "What is friction?",
    "What is the temperature of M02?",
    "Why is M01 overheating?",
    "Why is M04 overheating?",
    "Compare overheating in M01 and M04.",
    "How is M1 performing?",
    "Which machine is performing best among all machines?",
    "What is the temperature of M99?",
    "Why is M02 overheating?"
]

results = []

for i, query in enumerate(test_queries, start=1):

    print(f"\nRunning test {i}/{len(test_queries)}")
    print(query)

    start = time.perf_counter()

    try:
        report, trace = investigate(query)

        elapsed = time.perf_counter() - start

        results.append({
            "query": query,
            "report": report,
            "trace": trace,
            "tool_count": len(trace),
            "latency_seconds": round(elapsed, 2)
        })

    except Exception as e:
        results.append({
            "query": query,
            "error": str(e)
        })

    with open("eval_results.json", "w") as file:
        json.dump(results, file, indent=4)
    
    if i < len(test_queries):
        time.sleep(20)

print("\nEvaluation complete.")
print("Results saved to eval_results.json")
