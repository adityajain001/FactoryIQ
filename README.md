## FactoryIQ v1.1 — Industrial Intelligence Platform

Originally developed during the Agent Stack 48 hackathon, FactoryIQ has evolved into an interactive industrial intelligence and autonomous incident investigation platform.

**Live Applications**
- Upgraded version: https://factoryiq-v2.streamlit.app/
- Original hackathon version: https://factoryiq.streamlit.app/

### What's new in v1.1

- Redesigned industrial dashboard with six functional navigation sections.
- Searchable and filterable fleet inventory supporting variable numbers of machines.
- Deterministic anomaly detection across four sensor parameters.
- Interactive historical sensor charts with operating thresholds.
- Six autonomous diagnostic tools, including historical sensor retrieval.
- Shared sensor history module ensuring consistent data across the dashboard and agent.
- Historical trend analysis and threshold-crossing investigations.
- Persistent AI investigation panel with session-based history.
- Expandable investigation reports and downloadable results.
- Automated required-tool evaluation framework.

### v1.1 Evaluation Results

| Metric | Result |
|---|---:|
| Test queries | 7 |
| Execution success rate | 100% |
| Required-tool pass rate | 100% |
| Execution failures | 0 |

The benchmark validates required-tool invocation across general knowledge, sensor retrieval, diagnostic investigation, fleet analysis and historical reasoning tasks.

The prototype uses synthetic industrial data. These results do not establish overall diagnostic accuracy or production readiness.

# FactoryIQ

### Autonomous Industrial Incident Investigation Agent

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit-red)](https://factoryiq.streamlit.app)
![Python](https://img.shields.io/badge/Python-3.14-blue)
![License](https://img.shields.io/badge/License-MIT-green)

**Live Application:** https://factoryiq.streamlit.app

Built for Agent Stack 48 — AI Agents & Tools Hackathon.

## Problem Statement

Industrial incident investigations require engineers to
analyse sensor readings, maintenance records and equipment
specifications across multiple data sources.

Similar symptoms can arise from fundamentally different
mechanical faults, making root cause investigation
time-consuming and complex.

## Solution

FactoryIQ is an agentic AI application that autonomously
selects diagnostic tools, retrieves machine-specific
evidence, compares sensor readings against operating
limits and generates structured investigation reports.

Rather than relying solely on an LLM's internal knowledge,
FactoryIQ grounds its investigations in external data.

## Key Features

- Autonomous diagnostic tool selection
- Sensor readings and operating limit analysis
- Maintenance history retrieval
- Evidence-grounded root cause hypotheses
- Multi-machine and fleet-wide investigations
- Machine ID normalization
- False-premise detection
- Agent execution trace and observability
- Interactive industrial dashboard
- Downloadable investigation reports

## System Architecture

```mermaid
flowchart TD
    A[User Query] --> B[Streamlit Dashboard]
    B --> C[FactoryIQ Agent]
    C <--> D[Gemini LLM]
    C <--> E[Automatic Function Calling]
    E <--> F[Temperature Tool]
    E <--> G[Diagnostic Readings Tool]
    E <--> H[Machine Manual Tool]
    E <--> I[Maintenance History Tool]
    E <--> J[Fleet Overview Tool]
    F --> K[(Industrial Database)]
    G --> K
    H --> K
    I --> K
    J --> K
    C --> L[Investigation Report]
    C --> M[Execution Trace]
    L --> B
    M --> B
```

## Technology Stack

- Python
- Google Gemini 3.5 Flash Lite
- Google GenAI SDK
- Native automatic function calling
- Streamlit
- JSON-based industrial database
- GitHub Codespaces
- Streamlit Community Cloud

## Evaluation Results

The agent was evaluated on nine queries covering tool
selection, diagnostic reasoning, fleet analysis,
input normalization and robustness.

| Metric | Baseline | Improved |
|---|---:|---:|
| Execution success rate | 88.9% | 100% |
| Completed queries | 8/9 | 9/9 |
| Appropriate tool selection | 8/8 | 9/9 |
| Mean response latency | 2.87s | 1.95s |
| API rate limit failures | 1 | 0 |

Test execution and result collection were automated.
Tool selection and report correctness were manually assessed.

Results represent individual evaluation runs on synthetic
data and do not establish production-level accuracy.

## Engineering Improvements

- Explicit measurement metadata resolved previously
  observed incorrect airflow units.
- Machine ID normalization handles inputs such as M1
  and M01.
- Fleet-level retrieval reduced tool invocations from
  eight to one in an observed comparison task.
- Request pacing reduced evaluation rate-limit failures.
- Evidence-grounding instructions improved
  false-premise detection.

## Example Investigations

### Mechanical Fault

Query: Why is M01 overheating?

Evidence:
- Temperature: 95°C (limit: 80°C)
- Vibration: 8.2 mm/s (limit: 4.5 mm/s)
- Bearing lubrication overdue by 45 days

Leading hypothesis: Excessive mechanical friction
associated with overdue bearing lubrication.

### Cooling Fault

Query: Why is M04 overheating?

Evidence:
- Temperature: 98°C (limit: 80°C)
- Cooling airflow: 35% (minimum: 80%)
- Cooling filter replacement overdue

Leading hypothesis: Restricted cooling airflow.

### False-Premise Detection

Query: Why is M02 overheating?

FactoryIQ retrieves a temperature of 65°C against
an operating limit of 85°C and correctly concludes
that overheating is not supported by current evidence.

## Running Locally

Clone the repository and install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file:

```env
GEMINI_API_KEY=your_api_key
```

Launch the application:

```bash
streamlit run app.py
```

Run evaluations:

```bash
python evaluate.py
```

## Project Structure

- agent.py — Agent orchestration and diagnostic tools
- app.py — Streamlit dashboard
- machines.json — Simulated industrial database
- evaluate.py — Evaluation pipeline
- eval_results_baseline.json — Baseline results
- eval_results.json — Improved results
- requirements.txt — Application dependencies

## Limitations

- Synthetic dataset containing four industrial machines.
- Small evaluation benchmark with nine queries.
- Diagnostic hypotheses require physical verification.
- Public demo is subject to Gemini API rate limits.
- Production-grade security, retries and scalability
  remain future improvements.
- Latency measurements may vary across executions.

FactoryIQ is a decision-support prototype, not an
autonomous machine control system.

## Future Scope

- Real-time industrial IoT integration
- Historical sensor time-series analysis
- Technical manual retrieval using RAG
- Predictive maintenance
- MCP-based diagnostic tools
- Expanded automated evaluation benchmarks

## Author

Aditya Jain

IIT Delhi | Robotics | Manufacturing | AI/ML Engineering

## License

MIT
