import json
import re
import random
from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from agent import investigate, machines
from sensor_history import simulate_history, is_abnormal


st.set_page_config(
    page_title="FactoryIQ",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).parent

if "history" not in st.session_state:
    st.session_state.history = []

if not machines:
    st.warning("No machines registered.")
    st.stop()

SENSORS = {
    "temperature": {
        "label": "Temperature",
        "unit": "°C",
        "limit": "max_temperature",
        "direction": "max"
    },
    "vibration": {
        "label": "Vibration",
        "unit": "mm/s",
        "limit": "max_vibration",
        "direction": "max"
    },
    "airflow": {
        "label": "Cooling Airflow",
        "unit": "%",
        "limit": "min_airflow",
        "direction": "min"
    },
    "motor_load": {
        "label": "Motor Load",
        "unit": "%",
        "limit": "max_motor_load",
        "direction": "max"
    }
}



def get_anomalies(machine):

    anomalies = []

    for key, config in SENSORS.items():

        value = machine[key]
        limit = machine["manual"][config["limit"]]

        if is_abnormal(
            value, limit, config["direction"]
        ):
            anomalies.append(config["label"])

    return anomalies


fleet_data = []

for mid, machine in machines.items():

    anomalies = get_anomalies(machine)

    fleet_data.append({
        "Machine": mid,
        "Temp (°C)": machine["temperature"],
        "Vibration (mm/s)": machine["vibration"],
        "Airflow (%)": machine["airflow"],
        "Load (%)": machine["motor_load"],
        "Status": "Anomaly" if anomalies else "Normal",
        "Issues": ", ".join(anomalies)
    })

df = pd.DataFrame(fleet_data)

total = len(df)
abnormal = int((df["Status"] == "Anomaly").sum())
normal = total - abnormal



def sensor_card(mid, machine, key):

    config = SENSORS[key]

    value = machine[key]
    limit = machine["manual"][config["limit"]]

    abnormal = is_abnormal(
        value, limit, config["direction"]
    )

    readings = simulate_history(
        mid, key, value, limit, config["direction"]
    )

    color = "red" if abnormal else "green"

    with st.container(border=True):

        st.caption(config["label"])

        st.markdown(
            f"### :{color}[{value} {config['unit']}]"
        )

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=list(range(-23, 1)),
            y=readings,
            mode="lines",
            name="Simulated readings",
            line=dict(color="#38BDF8", width=3)
        ))

        fig.add_hline(
            y=limit,
            line_dash="dash",
            line_color="#F87171"
        )

        lower = min(min(readings), limit)
        upper = max(max(readings), limit)
        padding = max((upper - lower) * 0.15, 0.1)

        fig.update_layout(
            height=150,
            margin=dict(l=5, r=5, t=5, b=5),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False,
            xaxis=dict(
                title="Hours ago",
                showgrid=False
            ),
            yaxis=dict(
                showgrid=False,
                range=[
                    lower - padding,
                    upper + padding
                ]
            )
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            key=f"{mid}_{key}",
            config={"displayModeBar": False}
        )

        limit_type = (
            "Maximum"
            if config["direction"] == "max"
            else "Minimum"
        )

        st.caption(
            f"{limit_type}: {limit} {config['unit']}"
        )

        if abnormal:
            st.markdown(":red[● Outside operating limit]")
        else:
            st.markdown(":green[● Within operating limit]")


st.sidebar.title("🏭 FactoryIQ")
st.sidebar.caption("Industrial Intelligence")

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Machines",
        "Incidents",
        "AI Agent",
        "History",
        "Evals"
    ],
    label_visibility="collapsed"
)

st.sidebar.divider()

mid = st.sidebar.selectbox(
    "Select Machine",
    list(machines.keys())
)

machine = machines[mid]

st.sidebar.divider()
st.sidebar.caption("FactoryIQ v1.1")
st.sidebar.caption("Simulated Industrial Environment")


def show_fleet(filter_anomalies=False):

    filtered = df.copy()

    if filter_anomalies:
        filtered = filtered[
            filtered["Status"] == "Anomaly"
        ]

    search = st.text_input(
        "Search machines",
        placeholder="Search by machine ID"
    )

    if search:
        filtered = filtered[
            filtered["Machine"].str.contains(
                search,
                case=False,
                regex=False
            )
        ]

    if not filter_anomalies:

        status = st.selectbox(
            "Status",
            ["All", "Normal", "Anomaly"]
        )

        if status != "All":
            filtered = filtered[
                filtered["Status"] == status
            ]

    styled = filtered.style.map(
        lambda status: (
            "color: #F87171"
            if status == "Anomaly"
            else "color: #4ADE80"
        ),
        subset=["Status"]
    )

    st.dataframe(
        styled,
        hide_index=True,
        height=240,
        use_container_width=True
    )

    st.caption(
        f"Showing {len(filtered)} of {total} machines"
    )


def show_machine():

    st.subheader(f"Machine Diagnostics — {mid}")

    st.caption(
        "Illustrative 24-hour sensor simulation"
    )

    c1, c2 = st.columns(2)

    with c1:
        sensor_card(mid, machine, "temperature")
        sensor_card(mid, machine, "airflow")

    with c2:
        sensor_card(mid, machine, "vibration")
        sensor_card(mid, machine, "motor_load")

    with st.expander("Operating Specifications"):
        st.json(machine["manual"])

    with st.expander("Maintenance History"):
        st.write(machine["maintenance"])

st.title("🏭 FactoryIQ")

st.caption(
    "Autonomous Industrial Intelligence & Diagnostics"
)

st.info(
    "Simulated industrial data. Human decision support only."
)

dashboard, agent_panel = st.columns([3, 2])


with dashboard:

    if page == "Overview":

        c1, c2, c3 = st.columns(3)

        c1.metric("Assets", total, border=True)
        c2.metric("Normal", normal, border=True)
        c3.metric("Anomalies", abnormal, border=True)

        with st.container(border=True):

            st.subheader("Fleet Health")

            show_fleet()

        show_machine()

    elif page == "Machines":

        st.header("Machine Inventory")

        show_fleet()

        show_machine()

    elif page == "Incidents":

        st.header("Active Anomalies")

        st.caption(
            "Machines currently exceeding operating limits"
        )

        show_fleet(filter_anomalies=True)

    elif page == "AI Agent":

        st.header("Investigation Workspace")

        if st.session_state.history:

            latest = st.session_state.history[-1]

            st.caption(latest["query"])

            st.markdown(latest["report"])

        else:

            st.info(
                "Use the AI Agent panel to start an investigation."
            )

    elif page == "History":

        st.header("Investigation History")

        if not st.session_state.history:

            st.info("No investigations yet.")

        for i, result in reversed(
            list(enumerate(st.session_state.history))
        ):

            with st.expander(result["query"]):

                st.markdown(result["report"])

                st.caption(
                    f"Tool invocations: {len(result['trace'])}"
                )

                st.download_button(
                    "Download Report",
                    data=result["report"],
                    file_name=f"investigation_{i+1}.md",
                    mime="text/markdown",
                    key=f"history_download_{i}"
                )

    elif page == "Evals":

        st.header("Agent Evaluations")

        for label, filename in [
            ("Baseline", "eval_results_baseline.json"),
            ("Improved", "eval_results.json")
        ]:

            path = BASE_DIR / filename

            if not path.exists():
                st.warning(f"{label} results unavailable.")
                continue

            with open(path, "r") as file:
                results = json.load(file)

            completed = [
                r for r in results
                if "report" in r
            ]

            success = (
                100 * len(completed) / len(results)
                if results else 0
            )

            latencies = [
                r["latency_seconds"]
                for r in completed
                if "latency_seconds" in r
            ]

            latency = (
                sum(latencies) / len(latencies)
                if latencies else 0
            )

            with st.container(border=True):

                st.subheader(label)

                c1, c2 = st.columns(2)

                c1.metric(
                    "Execution Success",
                    f"{success:.1f}%"
                )

                c2.metric(
                    "Mean Latency",
                    f"{latency:.2f} s"
                )

        st.caption(
            "Recorded benchmark results on synthetic data."
        )

import textwrap

def extract_hypothesis(report):

    collecting = False
    lines = []

    for line in report.splitlines():

        clean = line.strip()

        clean = re.sub(
            r"^[-+*]\s+", "", clean
        )

        clean = clean.replace("**", "")
        clean = clean.replace("__", "")
        clean = clean.lstrip("# ").strip()

        lower = clean.lower()

        if lower.startswith("probable root cause"):

            collecting = True

            if ":" in clean:
                content = clean.split(":", 1)[1].strip()

                if content:
                    lines.append(content)

            continue

        if collecting:

            if lower.startswith((
                "missing information",
                "recommended verification steps"
            )):
                break

            if clean:
                lines.append(clean)

    if lines:

        return textwrap.shorten(
            " ".join(lines),
            width=400,
            placeholder="..."
        )

    return "See the full investigation report."



with agent_panel:

    with st.container(border=True):

        st.subheader("🧠 AI Agent")

        st.caption(
            "Autonomous Industrial Investigator"
        )

        # Input stays at the top
        query = st.chat_input(
            "Ask FactoryIQ...",
            key="factoryiq_input"
        )

        if query:

            with st.spinner("Investigating..."):

                try:

                    report, trace = investigate(query)

                    st.session_state.history.append({
                        "query": query,
                        "report": report,
                        "trace": trace
                    })

                    st.rerun()

                except Exception:

                    st.error(
                        "Investigation failed. "
                        "Please try again later."
                    )

        history = st.session_state.history

        if history:

            # Select any previous investigation
            selected = st.selectbox(
                "View investigation",
                options=list(
                    reversed(range(len(history)))
                ),
                format_func=lambda i: (
                    f"{i+1}. {history[i]['query']}"
                ),
                key=f"investigation_{len(history)}"
            )

            result = history[selected]

            # Scrollable results panel
            with st.container(height=450, border=False):

                st.info(result["query"])

                st.markdown("**Tools invoked**")

                st.caption(
                    f"{len(result['trace'])} tool invocations"
                )

                for event in result["trace"]:

                    tool_name = event["tool"].replace(
                        "_", " "
                    ).title()

                    st.write(
                        f"🔧 {tool_name} "
                        f"— {event['machine_id']}"
                    )

                if not result["trace"]:
                    st.caption("No diagnostic tools invoked.")

                st.divider()

                st.markdown("**Investigation finding**")

                st.write(
                    extract_hypothesis(result["report"])
                )

                with st.expander("View Full Report"):

                    st.markdown(result["report"])

            # Download stays outside scrolling area
            st.download_button(
                "⬇ Download Report",
                data=result["report"],
                file_name=f"investigation_{selected+1}.md",
                mime="text/markdown",
                use_container_width=True,
                key="latest_download"
            )

        else:

            st.info(
                "Ask FactoryIQ to investigate machine "
                "health, anomalies or fleet performance."
            )

            st.caption(
                f"Try: Investigate abnormal conditions in {mid}."
            )













# import streamlit as st
# from agent import investigate, machines

# st.set_page_config(
#     page_title="FactoryIQ",
#     page_icon="🏭",
#     layout="wide"
# )

# st.title("🏭 FactoryIQ")
# st.subheader("Autonomous Industrial Incident Investigation Agent")

# st.caption(
#     "AI-powered diagnostics using sensor readings, "
#     "maintenance records and machine specifications."
# )

# st.info(
#     "Simulated industrial data. "
#     "For decision support only, not direct machine control."
# )

# # Machine dashboard

# st.sidebar.header("Machine Database")

# machine_id = st.sidebar.selectbox(
#     "Select machine",
#     list(machines.keys())
# )

# machine = machines[machine_id]
# manual = machine["manual"]

# st.header(f"Machine Dashboard — {machine_id}")

# col1, col2, col3, col4 = st.columns(4)

# col1.metric(
#     "Temperature",
#     f"{machine['temperature']} °C"
# )

# col2.metric(
#     "Vibration",
#     f"{machine['vibration']} mm/s"
# )

# col3.metric(
#     "Cooling Airflow",
#     f"{machine['airflow']}%"
# )

# col4.metric(
#     "Motor Load",
#     f"{machine['motor_load']}%"
# )

# with st.expander("View operating specifications"):
#     st.json(manual)

# with st.expander("View maintenance history"):
#     st.write(machine["maintenance"])

# st.divider()

# # User input

# st.header("Incident Investigation")

# query = st.text_area(
#     "Describe the incident",
#     placeholder="Compare overheating in M01 and M04."
# )

# if st.button("Investigate", type="primary"):

#     st.session_state.pop("result", None)

#     if not query.strip():
#         st.warning("Please enter an incident description.")

#     else:
#         with st.spinner("Agent is investigating..."):
#             try:
#                 report, trace = investigate(query)

#                 st.session_state["result"] = {
#                     "report": report,
#                     "trace": trace,
#                     "query": query
#                 }

#             except Exception:
#                 st.error("Investigation failed. Please try again.")

# # Display investigation results

# if "result" in st.session_state:

#     result = st.session_state["result"]

#     report = result["report"]
#     trace = result["trace"]

#     st.caption(f"Investigation: {result['query']}")

#     st.subheader("Agent Execution Trace")

#     st.metric("Tool Invocations", len(trace))

#     if trace:
#         for i, event in enumerate(trace, start=1):
#             st.write(
#                 f"{i}. `{event['tool']}` — "
#                 f"Machine: {event['machine_id']}"
#             )
#     else:
#         st.caption("No external tools were invoked.")

#     st.divider()

#     st.header("Investigation Report")

#     st.markdown(report)

#     st.download_button(
#         label="Download Investigation Report",
#         data=report,
#         file_name="factoryiq_report.md",
#         mime="text/markdown"
#     )
