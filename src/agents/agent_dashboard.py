import streamlit as st
import pandas as pd
import json
import joblib

from pathlib import Path
from src.agents.flood_agents import CoordinatorAgent

PROJECT_ROOT = Path(__file__).resolve().parents[2]

MODEL_REPORT = (
    PROJECT_ROOT
    / "reports"
    / "historical_impact_model_evaluation.json"
)

MODEL_PATH = (
    PROJECT_ROOT
    / "models"
    / "historical_impact_classifier.joblib"
)


def render_agent_dashboard():

    st.divider()
    st.header("Agentic AI Flood Analysis and Resource Planning")

    st.write(
        "This prototype coordinates specialised Python agents "
        "to analyse historical flood information and prepare "
        "district-wise preparedness recommendations."
    )

    render_model_performance()
    render_historical_prediction_demo()

    if st.button("Run Agentic AI Analysis", type="primary"):

        with st.spinner("Agents are analysing the available datasets..."):

            try:
                result = CoordinatorAgent().run()
                st.session_state["agent_result"] = result
                st.success("Agent workflow completed successfully.")

            except Exception as error:
                st.error(f"Agent execution failed: {error}")
                return

    result = st.session_state.get("agent_result")

    if result is None:
        st.info("Click 'Run Agentic AI Analysis' to execute the agents.")
        return

    # =========================================================
    # 1. AGENT EXECUTION STATUS
    # =========================================================

    st.subheader("1. Agent Execution Status")

    for message in result["data_messages"]:
        st.write("✓", message)

    st.write("✓ Historical rainfall analysis completed.")
    st.write("✓ District assessment completed.")
    st.write("✓ Resource recommendations generated.")
    st.write("✓ Coordinator combined agent outputs.")

    # =========================================================
    # 2. HISTORICAL RAINFALL ANALYSIS
    # =========================================================

    st.subheader("2. Historical Rainfall Analysis")

    rainfall = result["rainfall_analysis"]

    col1, col2 = st.columns(2)

    col1.metric(
        "Historical events analysed",
        rainfall["events_analysed"]
    )

    col2.metric(
        "Analysis status",
        rainfall["status"]
    )

    findings = rainfall.get("findings", {})

    if isinstance(findings, dict) and findings:

        rainfall_rows = []

        for metric, values in findings.items():

            rainfall_rows.append({
                "Metric": metric,
                "Average": values["average"],
                "Minimum": values["minimum"],
                "Maximum": values["maximum"]
            })

        st.dataframe(
            pd.DataFrame(rainfall_rows),
            use_container_width=True,
            hide_index=True
        )

    st.warning(
        "Rainfall analysis is based on historical Guwahati data. "
        "It is exploratory and is not a validated live flood prediction."
    )

    # =========================================================
    # 3. DISTRICT-WISE ASSESSMENT
    # =========================================================

    st.subheader("3. District-Wise Assessment")

    district_df = result["district_assessment"].copy()

    if district_df.empty:
        st.warning("No district assessment data is available.")
        return

    priority_counts = district_df["planning_priority"].value_counts()

    st.write("**District planning priority summary**")

    cols = st.columns(4)

    priority_labels = [
        "Priority for review",
        "Standard review",
        "Further review",
        "Insufficient data"
    ]

    for col, label in zip(cols, priority_labels):

        col.metric(
            label,
            int(priority_counts.get(label, 0))
        )

    # District assessment table

    st.write("**District-wise planning assessment**")

    display_columns = {
        "district": "District",
        "latest_reporting_year": "Latest reporting year",
        "latest_reported_population_affected":
            "Latest reported population affected",
        "population_affected":
            "Cumulative historical population affected",
        "years_with_reported_population":
            "Years with population reported",
        "planning_priority": "Planning priority",
        "data_verification_status": "Data verification status",
        "zero_population_flag": "Zero-value review"
    }

    available_columns = {
        key: value
        for key, value in display_columns.items()
        if key in district_df.columns
    }

    display_df = district_df[
        list(available_columns)
    ].rename(columns=available_columns)

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    st.caption(
        "Latest reported population is the latest available reported figure "
        "for each district. Cumulative population is a historical reference "
        "and may include repeated people across years. Planning priorities "
        "are preliminary review indicators, not live flood-risk predictions. "
        "Recorded zero values are retained and flagged for review."
    )

    # =========================================================
    # 4. RESOURCE RECOMMENDATIONS
    # =========================================================

    st.subheader("4. Resource Recommendations")

    recommendations = result["resource_recommendations"]

    if not recommendations:
        st.info("No resource recommendations are available.")
        return

    district_names = [
        item["district"] for item in recommendations
    ]

    selected_district = st.selectbox(
        "Select a district to view recommendations",
        district_names,
        key="agent_recommendation_district"
    )

    selected_result = next(
        item for item in recommendations
        if item["district"] == selected_district
    )

    st.write(
        "**Planning priority:**",
        selected_result["planning_priority"]
    )

    population = selected_result["reported_population_affected"]

    st.write(
        "**Cumulative reported historical population affected:**",
        (
            f"{population:,.0f}"
            if pd.notna(population)
            else "Not reported"
        )
    )

    # Display latest-year information

    district_match = district_df[
        district_df["district"] == selected_district
    ]

    if not district_match.empty:

        latest_population = district_match.iloc[0][
            "latest_reported_population_affected"
        ]

        latest_year = district_match.iloc[0][
            "latest_reporting_year"
        ]

        st.write(
            "**Latest reported population affected:**",
            (
                f"{latest_population:,.0f}"
                if pd.notna(latest_population)
                else "Not reported"
            )
        )

        st.write(
            "**Latest reporting year:**",
            (
                int(latest_year)
                if pd.notna(latest_year)
                else "Not available"
            )
        )

        zero_flag = district_match.iloc[0]["zero_population_flag"]

        if zero_flag == "Review recorded zero":

            st.warning(
                "This district has a recorded zero population value. "
                "Review the original source before interpreting it as no impact."
            )

    st.write("**Suggested preparedness actions:**")

    for action in selected_result["recommended_actions"]:

        st.checkbox(
            action,
            key=f"agent_action_{selected_district}_{action}"
        )

    # =========================================================
    # 5. AGENT ANALYSIS LIMITATIONS
    # =========================================================

    st.subheader("5. Agent Analysis Limitations")

    st.info(
        """
        - The current agents use transparent, rule-based Python logic.
        - Latest reported population is used for preliminary district review.
        - Cumulative historical population is shown separately as a reference.
        - The same people may appear in multiple years.
        - Missing records are not treated as zero.
        - Recorded zero values may require source-level review.
        - Recommendations are preparedness suggestions, not automatic
          resource allocation decisions.
        - Live river-level monitoring and validated district-level
          flood prediction have not yet been implemented.
        """
    )

    # =========================================================
    # 6. FIVE-AGENT WORKFLOW ARCHITECTURE
    # =========================================================

    st.divider()

    st.subheader("6. Five-Agent Workflow Architecture")

    st.caption(
        "The coordinator manages the workflow and combines "
        "the outputs from the specialised agents."
    )

    workflow = [
        (
            "1. Data Agent",
            "Loads district flood history and rainfall data"
        ),
        (
            "2. Flood Analysis Agent",
            "Analyses historical rainfall events"
        ),
        (
            "3. District Assessment Agent",
            "Assesses latest and historical district impact"
        ),
        (
            "4. Resource Recommendation Agent",
            "Suggests preparedness actions"
        ),
        (
            "5. Coordinator Agent",
            "Coordinates the workflow and combines results"
        ),
    ]

    for title, description in workflow:

        st.info(f"**{title}**\n\n{description}")

        if title != workflow[-1][0]:

            st.markdown(
                "<div style='text-align:center; font-size:24px;'>↓</div>",
                unsafe_allow_html=True
            )


# =============================================================
# MACHINE LEARNING MODEL PERFORMANCE
# =============================================================

def render_model_performance():

    st.divider()
    st.subheader("Machine Learning Model Performance")

    if not MODEL_REPORT.exists():

        st.warning(
            "Model evaluation report not found. Train the model first."
        )
        return

    try:

        with open(MODEL_REPORT, "r", encoding="utf-8") as file:
            report = json.load(file)

        accuracy = report["decision_tree_accuracy"] * 100
        f1 = report["decision_tree_macro_f1"] * 100

        balanced_accuracy = (
            report["decision_tree_balanced_accuracy"] * 100
        )

        baseline = report["majority_baseline_accuracy"] * 100

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Model Accuracy", f"{accuracy:.1f}%")
        col2.metric("Macro F1-Score", f"{f1:.1f}%")
        col3.metric("Balanced Accuracy", f"{balanced_accuracy:.1f}%")
        col4.metric("Baseline Accuracy", f"{baseline:.1f}%")

        st.write("Model:", report["model"])
        st.write("Evaluation records:", report["records"])
        st.write("Validation:", report["cross_validation"])

        st.caption(
            "Retrospective historical impact classification "
            "using leave-one-out cross-validation."
        )

        st.warning(
            "These metrics do not represent future flood forecasting "
            "accuracy. The model uses historical event information, "
            "including deaths and districts affected."
        )

    except (
        KeyError,
        ValueError,
        OSError,
        json.JSONDecodeError
    ) as error:

        st.error(f"Could not load model evaluation: {error}")


# =============================================================
# HISTORICAL FLOOD IMPACT PREDICTION DEMO
# =============================================================

def render_historical_prediction_demo():

    st.divider()
    st.subheader("Historical Flood Impact Prediction Demo")

    st.write(
        "Enter historical event details to classify the recorded "
        "flood impact category."
    )

    if not MODEL_PATH.exists():

        st.error("Trained model file not found.")
        return

    year = st.number_input(
        "Year",
        min_value=2015,
        max_value=2030,
        value=2024,
        step=1
    )

    districts_affected = st.number_input(
        "Number of districts affected",
        min_value=0,
        max_value=40,
        value=20,
        step=1
    )

    deaths = st.number_input(
        "Number of deaths",
        min_value=0,
        max_value=10000,
        value=40,
        step=1
    )

    if st.button("Predict Historical Impact", type="primary"):

        try:

            model = joblib.load(MODEL_PATH)

            input_data = pd.DataFrame(
                [[year, districts_affected, deaths]],
                columns=["year", "districts_affected", "deaths"]
            )

            prediction = model.predict(input_data)[0]

            st.success(f"Predicted category: {prediction}")

        except Exception as error:

            st.error(f"Prediction failed: {error}")

    st.warning(
        "This is an experimental retrospective classification demo. "
        "It is not a live flood forecast or an advance warning system."
    )