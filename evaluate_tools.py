import json
import time

from agent import investigate

TEST_CASES = [
    {
        "query": "What is friction?",
        "required_tools": [],
        "expect_no_tools": True
    },
    {
        "query": "What is the temperature of M02?",
        "required_tools": ["get_temperature"]
    },
    {
        "query": "Why is M01 overheating?",
        "required_tools": [
            "get_temperature",
            "get_diagnostic_readings",
            "get_machine_manual",
            "get_maintenance_history"
        ]
    },
    {
        "query": "Which machines have abnormal operating conditions?",
        "required_tools": ["get_fleet_overview"]
    },
    {
        "query": "How has M01's temperature changed over the past 24 hours?",
        "required_tools": ["get_sensor_history"]
    },
    {
        "query": "When did M04's cooling airflow fall below its operating limit?",
        "required_tools": ["get_sensor_history"]
    },
    {
        "query": "Compare the temperature and vibration trends of M01.",
        "required_tools": ["get_sensor_history"]
    }
]

def evaluate_tool_selection(test, trace):

    actual_tools = {
        event["tool"]
        for event in trace
    }

    required_tools = set(
        test["required_tools"]
    )

    if test.get("expect_no_tools", False):
        return len(actual_tools) == 0

    return required_tools.issubset(actual_tools)

required = {"get_sensor_history"}

actual = {
    "get_sensor_history",
    "get_machine_manual"
}

results = []

for i, test in enumerate(TEST_CASES, start=1):

    print(f"\nTest {i}/{len(TEST_CASES)}")
    print(test["query"])

    start = time.perf_counter()

    try:

        report, trace = investigate(test["query"])

        elapsed = time.perf_counter() - start

        passed = evaluate_tool_selection(
            test, trace
        )

        results.append({
            "query": test["query"],
            "required_tools": test["required_tools"],
            "actual_tools": [
                event["tool"] for event in trace
            ],
            "passed": passed,
            "execution_success": True,
            "latency_seconds": round(elapsed, 2),
            "trace": trace,
            "report": report
        })

        print("PASS" if passed else "FAIL")

    except Exception as e:

        results.append({
            "query": test["query"],
            "passed": False,
            "execution_success": False,
            "error": str(e)
        })

        print("EXECUTION FAILED")

    with open("eval_results_v1.1.json", "w") as file:
        json.dump(results, file, indent=4)

    if i < len(TEST_CASES):
        time.sleep(20)


passed = sum(r["passed"] for r in results)

completed = sum(
    r["execution_success"] for r in results
)

total = len(results)

print("\nEvaluation Summary")

print(f"Total tests: {total}")
print(f"Completed: {completed}/{total}")
print(f"Passed: {passed}/{total}")

print(
    f"End-to-end pass rate: "
    f"{100 * passed / total:.2f}%"
)

if completed:
    print(
        f"Required-tool pass rate among completed tests: "
        f"{100 * passed / completed:.2f}%"
    )

