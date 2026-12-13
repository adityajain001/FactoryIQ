
import streamlit as st
from agent import investigate, machines

st.set_page_config(
    page_title="FactoryIQ",
    page_icon="🏭",
    layout="wide"
)

st.title("🏭 FactoryIQ")
st.subheader("Autonomous Industrial Incident Investigation Agent")

st.caption(
    "AI-powered diagnostics using sensor readings, "
    "maintenance records and machine specifications."
)

st.info(
    "Simulated industrial data. "
    "For decision support only, not direct machine control."
)

# Machine dashboard

st.sidebar.header("Machine Database")

machine_id = st.sidebar.selectbox(
    "Select machine",
    list(machines.keys())
)

machine = machines[machine_id]
manual = machine["manual"]

st.header(f"Machine Dashboard — {machine_id}")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Temperature",
    f"{machine['temperature']} °C"
)

col2.metric(
    "Vibration",
    f"{machine['vibration']} mm/s"
)

col3.metric(
    "Cooling Airflow",
    f"{machine['airflow']}%"
)

col4.metric(
    "Motor Load",
    f"{machine['motor_load']}%"
)

with st.expander("View operating specifications"):
    st.json(manual)

with st.expander("View maintenance history"):
    st.write(machine["maintenance"])

st.divider()

# User input

st.header("Incident Investigation")

query = st.text_area(
    "Describe the incident",
    placeholder="Compare overheating in M01 and M04."
)

if st.button("Investigate", type="primary"):

    st.session_state.pop("result", None)

    if not query.strip():
        st.warning("Please enter an incident description.")

    else:
        with st.spinner("Agent is investigating..."):
            try:
                report, trace = investigate(query)

                st.session_state["result"] = {
                    "report": report,
                    "trace": trace,
                    "query": query
                }

            except Exception:
                st.error("Investigation failed. Please try again.")

# Display investigation results

if "result" in st.session_state:

    result = st.session_state["result"]

    report = result["report"]
    trace = result["trace"]

    st.caption(f"Investigation: {result['query']}")

    st.subheader("Agent Execution Trace")

    st.metric("Tool Invocations", len(trace))

    if trace:
        for i, event in enumerate(trace, start=1):
            st.write(
                f"{i}. `{event['tool']}` — "
                f"Machine: {event['machine_id']}"
            )
    else:
        st.caption("No external tools were invoked.")

    st.divider()

    st.header("Investigation Report")

    st.markdown(report)

    st.download_button(
        label="Download Investigation Report",
        data=report,
        file_name="factoryiq_report.md",
        mime="text/markdown"
    )
