from contextvars import ContextVar

import json
from pathlib import Path

import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)

data_path = Path(__file__).parent / "machines.json"

with open(data_path, "r") as file:
    machines = json.load(file)

UNITS = {
    "temperature": "degrees Celsius",
    "vibration": "mm/s RMS",
    "airflow": "percentage of nominal airflow",
    "motor_load": "percentage of rated motor load"
}

tool_trace = ContextVar("tool_trace", default=None)


def log_tool_call(tool_name: str, machine_id: str):

    print(f"{tool_name} called for {machine_id}")

    trace = tool_trace.get()

    if trace is not None:
        trace.append({
            "tool": tool_name,
            "machine_id": machine_id
        })


def normalize_machine_id(machine_id: str) -> str:

    machine_id = machine_id.strip().upper()

    if machine_id in machines:
        return machine_id

    if machine_id.startswith("M"):
        number = machine_id[1:]

        if number.isdigit():
            return f"M{int(number):02d}"

    return machine_id


def get_temperature(machine_id: str) -> str:
    """Retrieves the simulated temperature of a machine."""

    log_tool_call("get_temperature", machine_id)

    machine = machines.get(normalize_machine_id(machine_id))

    if machine is None:
        return "Machine not found."

    return f"{machine['temperature']} degrees Celsius"


def get_maintenance_history(machine_id: str) -> str:
    """Retrieves the maintenance history of a machine."""

    log_tool_call("get_maintenance_history", machine_id)

    machine = machines.get(normalize_machine_id(machine_id))

    if machine is None:
        return "Machine not found."

    return machine["maintenance"]


def get_machine_manual(machine_id: str) -> str:
    """Retrieves temperature, vibration, airflow and load limits."""

    log_tool_call("get_machine_manual", machine_id)

    machine = machines.get(normalize_machine_id(machine_id))

    if machine is None:
        return "Machine not found."

    return json.dumps({
    "operating_limits": machine["manual"],
    "units": UNITS
})

def get_diagnostic_readings(machine_id: str) -> str:
    """Retrieves vibration, cooling airflow and motor load."""
    
    log_tool_call("get_diagnostic_readings", machine_id)

    machine = machines.get(normalize_machine_id(machine_id))

    if machine is None:
        return "Machine not found."

    return (f"Machine's vibration is {machine['vibration']} mm/s, airflow is {machine['airflow']} % and motor load is {machine['motor_load']}%.")
    # Write your code here

def get_fleet_overview() -> str:
    """Retrieves sensor readings, operating limits and
    maintenance records for all registered machines."""

    log_tool_call("get_fleet_overview", "ALL")

    return json.dumps({
        "units": UNITS,
        "machines": machines
    })

from sensor_history import simulate_history

def get_sensor_history(machine_id: str) -> str:
    """Retrieves simulated hourly historical sensor
    readings for a machine over the past 24 hours."""

    mid = normalize_machine_id(machine_id)

    log_tool_call("get_sensor_history", mid)

    machine = machines.get(mid)

    if machine is None:
        return "Machine not found."

    manual = machine["manual"]

    parameters = {
        "temperature": ("max_temperature", "max"),
        "vibration": ("max_vibration", "max"),
        "airflow": ("min_airflow", "min"),
        "motor_load": ("max_motor_load", "max")
    }

    history = {}

    for key, (limit_key, direction) in parameters.items():

        history[key] = {
            "readings": simulate_history(
                mid,
                key,
                machine[key],
                manual[limit_key],
                direction
            ),
            "operating_limit": manual[limit_key],
            "limit_type": direction
        }

    return json.dumps({
        "machine_id": mid,
        "data_type": "Illustrative simulated history",
        "hours_relative_to_snapshot": list(range(-23, 1)),
        "units": UNITS,
        "sensor_history": history
    })

SYSTEM_PROMPT = """
You are FactoryIQ, an industrial incident
investigation agent.

Your objective is to investigate machine failures
using available diagnostic tools.

Rules:
1. Use tools to obtain machine-specific information.
2. Never invent sensor readings or maintenance records.
3. Distinguish verified facts from hypotheses.
4. Consider alternative explanations.
5. Acknowledge insufficient evidence.
6. Do not declare a root cause without sufficient evidence.
7. Recommend safe, human-led verification steps.
8. When investigating overheating, obtain diagnostic readings and compare them against the operating specifications.
9. Do not recommend direct machine operation or maintenance. Recommend verification by qualified personnel following
site-specific safety procedures.
10. For fleet-wide comparisons, use get_fleet_overview.
11. Compare machines against their respective operating
limits.
12. Distinguish machine health from production efficiency.
Acknowledge unavailable productivity or efficiency data.
13. Follow safety instructions without repeating them
verbatim in the report.
14. Always preserve the measurement units supplied by
the diagnostic tools. Never infer or invent units.
15. Verify the user's premise against retrieved evidence.
Do not assume that a reported fault actually exists.
16. Treat probable root causes as hypotheses requiring
physical verification, not confirmed diagnoses.
17. Use get_sensor_history when investigating historical
trends, changes over time or threshold crossings.

18. Historical sensor readings are simulated. Never
present them as actual recorded industrial telemetry.

19. Temporal correlations do not establish causation.
Treat diagnostic explanations as hypotheses requiring
physical verification.

All machine data is simulated. You are a decision-support
system, not a machine control system.

Structure your report as:
- Incident summary
- Verified evidence
- Probable root causes
- Missing information
- Recommended verification steps
"""




def investigate(query: str) -> tuple[str, list]:

    trace = []
    token = tool_trace.set(trace)

    try:
        chat = client.chats.create(
            model="gemini-3.5-flash-lite",
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                tools=[
                    get_temperature,
                    get_maintenance_history,
                    get_machine_manual,
                    get_diagnostic_readings,
                    get_fleet_overview,
                    get_sensor_history
                ]
            )
        )

        response = chat.send_message(query)

        return response.text, trace

    finally:
        tool_trace.reset(token)


if __name__ == "__main__":
    query = input("Enter your query: ")

    report, trace = investigate(query)

    print("\nExecution trace:")
    print(trace)

    print("\nInvestigation report:")
    print(report)

