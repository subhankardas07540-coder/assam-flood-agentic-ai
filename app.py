
import pandas as pd
import streamlit as st
import plotly.express as px
from src.flood_risk_planner import render_flood_risk_planner
from src.agents.agent_dashboard import render_agent_dashboard
from pathlib import Path

# ---------------- PAGE CONFIGURATION ----------------

st.set_page_config(
    page_title="Assam Agentic AI Flood Management",
    page_icon="🌊",
    layout="wide",
)

st.title("Assam Agentic AI Flood Management")

st.caption(
    "Historical flood-wave summaries (2015–2025). "
    "Wave totals may overlap and are not official annual totals."
)

# ---------------- HISTORICAL SUMMARY ----------------

data_path = Path("reports/historical_flood_summary_2015_2025.csv")

if not data_path.exists():
    st.error(f"Historical summary file not found: {data_path}")
    st.stop()

df = pd.read_csv(data_path)

df["year"] = pd.to_numeric(df["year"], errors="coerce")

years = sorted(df["year"].dropna().astype(int).unique().tolist())

selected_years = st.multiselect(
    "Select historical summary years",
    options=years,
    default=years,
    key="historical_years",
)

view = df[df["year"].isin(selected_years)].copy()

if view.empty:
    st.info("Select at least one year to display the historical dashboard.")
else:
    view = view.sort_values("year")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Flood waves", f'{int(view["flood_waves"].sum()):,}')
    col2.metric(
        "Villages reported across waves",
        f'{int(view["villages_reported_across_waves"].sum()):,}',
    )
    col3.metric(
        "Population reported across waves",
        f'{int(view["population_reported_across_waves"].sum()):,}',
    )
    col4.metric(
        "Recorded flood deaths across waves",
        f'{int(view["recorded_flood_deaths"].sum()):,}',
    )

    st.subheader("Historical flood impact by year")

    metric_options = [
        "villages_reported_across_waves",
        "population_reported_across_waves",
        "recorded_flood_deaths",
        "flood_waves",
    ]

    labels = {
        "villages_reported_across_waves": "Villages reported across waves",
        "population_reported_across_waves": "Population reported across waves",
        "recorded_flood_deaths": "Recorded flood deaths across waves",
        "flood_waves": "Number of flood waves",
    }

    metric = st.selectbox(
        "Choose a historical measure",
        metric_options,
        format_func=lambda value: labels[value],
        key="historical_metric",
    )

    fig = px.bar(
        view,
        x="year",
        y=metric,
        title=labels[metric],
        labels={"year": "Year", metric: labels[metric]},
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Historical summary table")
    st.dataframe(view, use_container_width=True, hide_index=True)

st.warning(
    "Historical flood-wave totals may overlap. They should not be "
    "interpreted as unique annual totals or as a live flood forecast."
)

# ---------------- DISTRICT-WISE FLOOD ANALYSIS ----------------

st.divider()
st.header("District-wise Flood Analysis")

impact_path = Path("data/processed/district_flood_history_2015_2025.csv")
deaths_path = Path("data/processed/district_flood_history_2015_2025.csv")

if not impact_path.exists():
    st.error(f"District impact dataset not found: {impact_path}")
    st.stop()

district_df = pd.read_csv(impact_path)

required_impact_columns = [
    "year",
    "district",
    "villages_affected",
    "population_affected",
]

missing_columns = [
    column for column in required_impact_columns
    if column not in district_df.columns
]

if missing_columns:
    st.error("District impact dataset is missing columns: " + ", ".join(missing_columns))
    st.stop()

district_df["year"] = pd.to_numeric(district_df["year"], errors="coerce")
district_df["villages_affected"] = pd.to_numeric(
    district_df["villages_affected"], errors="coerce"
)
district_df["population_affected"] = pd.to_numeric(
    district_df["population_affected"], errors="coerce"
)

available_district_years = sorted(
    district_df["year"].dropna().astype(int).unique().tolist()
)

if not available_district_years:
    st.warning("No district-year data is available.")
    st.stop()

selected_district_year = st.selectbox(
    "Select district data year",
    options=available_district_years,
    index=len(available_district_years) - 1,
    key="district_year",
)

year_df = district_df[
    district_df["year"] == selected_district_year
].copy()

st.subheader(f"District impact summary — {selected_district_year}")

# Warn about missing values in the selected district-year records.
missing_fields = []
for column, label in [
    ("villages_affected", "village counts"),
    ("population_affected", "population affected"),
    ("flood_deaths", "flood deaths"),
    ("urban_flood_deaths", "urban flood deaths"),
    ("landslide_deaths", "landslide deaths"),
]:
    if column in year_df.columns and year_df[column].isna().any():
        missing_fields.append(
            f"{label}: {int(year_df[column].isna().sum())} missing"
        )

if missing_fields:
    st.warning(
        "Missing data in the selected year: "
        + "; ".join(missing_fields)
        + ". Missing values are not treated as zero."
    )
else:
    st.success("No missing values found in the checked impact fields.")

st.subheader("Data quality and source verification")

if "data_status" in year_df.columns:
    raw_statuses = year_df["data_status"]
    normalized_statuses = raw_statuses.astype("string").str.strip()
    missing_status_count = int(
        (
            raw_statuses.isna()
            | normalized_statuses.eq("").fillna(False)
            | normalized_statuses.str.casefold()
                .eq("status not specified").fillna(False)
        ).sum()
    )

    statuses = raw_statuses.fillna(
        "Status not specified"
    ).astype(str).str.strip()
    statuses = statuses.replace("", "Status not specified")

    explicitly_verified = statuses.str.contains(
        r"\bverified\b", case=False, na=False
    )
    verified_count = int(explicitly_verified.sum())
    not_explicitly_verified_count = int((~explicitly_verified).sum())

    quality_col1, quality_col2, quality_col3 = st.columns(3)
    quality_col1.metric(
        "Explicitly marked verified", verified_count
    )
    quality_col2.metric(
        "Not explicitly marked verified", not_explicitly_verified_count
    )
    quality_col3.metric(
        "Missing village counts",
        int(year_df["villages_affected"].isna().sum())
    )

    st.metric(
        "Missing population values",
        int(year_df["population_affected"].isna().sum())
    )

    st.metric(
        "Missing source-status labels",
        missing_status_count
    )

    st.subheader("Missing death data")

    death_col1, death_col2, death_col3 = st.columns(3)
    death_col1.metric(
        "Missing flood-death values",
        int(year_df["flood_deaths"].isna().sum())
    )
    death_col2.metric(
        "Missing urban-flood-death values",
        int(year_df["urban_flood_deaths"].isna().sum())
    )
    death_col3.metric(
        "Missing landslide-death values",
        int(year_df["landslide_deaths"].isna().sum())
    )


    st.subheader("Data completeness")

    completeness_columns = [
        ("Village counts", "villages_affected"),
        ("Population affected", "population_affected"),
        ("Flood deaths", "flood_deaths"),
        ("Urban flood deaths", "urban_flood_deaths"),
        ("Landslide deaths", "landslide_deaths"),
    ]

    completeness_data = []
    for label, column in completeness_columns:
        if column in year_df.columns:
            total = len(year_df)
            available = int(year_df[column].notna().sum())
            percentage = (available / total * 100) if total else 0
            completeness_data.append({
                "Data field": label,
                "Available records": available,
                "Missing records": total - available,
                "Completeness (%)": round(percentage, 1),
            })

    st.dataframe(
        completeness_data,
        use_container_width=True,
        hide_index=True,
    )

    if not_explicitly_verified_count:
        st.warning(
            "Some records are not explicitly marked verified. "
            "This describes their recorded status, not proof that the figures "
            "are incorrect. Check the original source before relying on them."
        )

    status_summary = (
        statuses.value_counts()
        .rename_axis("Recorded source status")
        .reset_index(name="Record count")
    )
    st.caption(
        "Status labels describe recorded provenance and review notes. "
        "They do not independently establish that every value is correct."
    )
    st.dataframe(status_summary, use_container_width=True, hide_index=True)
else:
    st.info(
        "No data_status column is available, so source verification "
        "cannot be summarized."
    )

col1, col2, col3 = st.columns(3)

col1.metric("Districts listed", f'{year_df["district"].nunique():,}')

villages_total = year_df["villages_affected"].sum(min_count=1)
col2.metric(
    "Villages affected (reported)",
    f"{int(villages_total):,}" if pd.notna(villages_total) else "Not available",
)

population_total = year_df["population_affected"].sum(min_count=1)
col3.metric(
    "Population affected (reported)",
    f"{int(population_total):,}"
    if pd.notna(population_total)
    else "Not available",
)

st.caption(
    "District impact figures come from the relevant memorandum reporting period. "
    "Missing values are not treated as zero. These figures may not be directly "
    "comparable to the historical flood-wave summaries above."
)

# ---------------- POPULATION CHART ----------------

st.subheader(f"Population affected by district — {selected_district_year}")

population_df = (
    year_df.dropna(subset=["population_affected"])
    .nlargest(15, "population_affected")
    .sort_values("population_affected")
)

if population_df.empty:
    st.info("No population figures are available for this year.")
else:
    fig_population = px.bar(
        population_df,
        x="population_affected",
        y="district",
        orientation="h",
        title="Top 15 districts by reported population affected",
        labels={
            "population_affected": "Population affected",
            "district": "District",
        },
    )
    st.plotly_chart(fig_population, use_container_width=True)

# ---------------- VILLAGES CHART ----------------

st.subheader(f"Villages affected by district — {selected_district_year}")

villages_df = (
    year_df.dropna(subset=["villages_affected"])
    .nlargest(15, "villages_affected")
    .sort_values("villages_affected")
)

if villages_df.empty:
    st.info("No village figures are available for this year.")
else:
    fig_villages = px.bar(
        villages_df,
        x="villages_affected",
        y="district",
        orientation="h",
        title="Top 15 districts by reported villages affected",
        labels={
            "villages_affected": "Villages affected",
            "district": "District",
        },
    )
    st.plotly_chart(fig_villages, use_container_width=True)

# ---------------- DISTRICT IMPACT TABLE ----------------

st.subheader(f"District impact data table — {selected_district_year}")

impact_display = year_df.sort_values(
    "population_affected",
    ascending=False,
    na_position="last",
).copy()

impact_display = impact_display.rename(columns={
    "year": "Year",
    "district": "District",
    "villages_affected": "Villages affected",
    "population_affected": "Population affected",
    "flood_deaths": "Flood deaths",
    "urban_flood_deaths": "Urban-flood deaths",
    "landslide_deaths": "Landslide deaths",
    "data_status": "Data verification status",
})

impact_display = impact_display.astype("string").fillna("Not reported")

st.dataframe(
    impact_display,
    use_container_width=True,
    hide_index=True,
)

# ---------------- DISTRICT DEATH ANALYSIS ----------------

st.divider()
st.subheader(f"Recorded deaths by district — {selected_district_year}")

if not deaths_path.exists():
    st.info("The district death dataset is not available yet.")
else:
    deaths_df = pd.read_csv(deaths_path)

    required_death_columns = [
        "year",
        "district",
        "flood_deaths",
        "urban_flood_deaths",
        "landslide_deaths",
    ]

    missing_death_columns = [
        column for column in required_death_columns
        if column not in deaths_df.columns
    ]

    if missing_death_columns:
        st.error(
            "District death dataset is missing columns: "
            + ", ".join(missing_death_columns)
        )
    else:
        deaths_df["year"] = pd.to_numeric(
            deaths_df["year"], errors="coerce"
        )

        death_columns = [
            "flood_deaths",
            "urban_flood_deaths",
            "landslide_deaths",
        ]

        for column in death_columns:
            deaths_df[column] = pd.to_numeric(
                deaths_df[column], errors="coerce"
            )

        deaths_year_df = deaths_df[
            deaths_df["year"] == selected_district_year
        ].copy()

        if deaths_year_df.empty:
            st.info(
                f"No district death data is available for "
                f"{selected_district_year} yet."
            )
        else:
            st.caption(
                "Only districts listed in the memorandum's death table are shown. "
                "A missing district does not necessarily have zero deaths. "
                "Flood, urban-flood, and landslide deaths are separate categories."
            )

            death_col1, death_col2, death_col3 = st.columns(3)

            flood_total = deaths_year_df["flood_deaths"].sum(min_count=1)
            urban_total = deaths_year_df["urban_flood_deaths"].sum(min_count=1)
            landslide_total = deaths_year_df["landslide_deaths"].sum(min_count=1)

            death_col1.metric(
                "Recorded flood deaths",
                f"{int(flood_total):,}" if pd.notna(flood_total) else "Not available",
            )
            death_col2.metric(
                "Urban-flood deaths",
                f"{int(urban_total):,}" if pd.notna(urban_total) else "Not available",
            )
            death_col3.metric(
                "Landslide deaths",
                f"{int(landslide_total):,}" if pd.notna(landslide_total) else "Not available",
            )

            death_chart_df = deaths_year_df.melt(
                id_vars=["district"],
                value_vars=death_columns,
                var_name="death_category",
                value_name="reported_deaths",
            )

            fig_deaths = px.bar(
                death_chart_df,
                x="district",
                y="reported_deaths",
                color="death_category",
                barmode="group",
                title="Reported deaths by category",
                labels={
                    "district": "District",
                    "reported_deaths": "Reported deaths",
                    "death_category": "Death category",
                },
            )

            fig_deaths.update_layout(xaxis_tickangle=-45)
            st.plotly_chart(fig_deaths, use_container_width=True)

            st.subheader("District death data table")

            deaths_display = deaths_year_df.sort_values(
                "flood_deaths",
                ascending=False,
                na_position="last",
            ).copy()

            deaths_display = deaths_display.rename(columns={
                "year": "Year",
                "district": "District",
                "villages_affected": "Villages affected",
                "population_affected": "Population affected",
                "flood_deaths": "Flood deaths",
                "urban_flood_deaths": "Urban-flood deaths",
                "landslide_deaths": "Landslide deaths",
                "data_status": "Data verification status",
            })

            deaths_display = deaths_display.astype("string").fillna("Not reported")

            st.dataframe(
                deaths_display,
                use_container_width=True,
                hide_index=True,
            )

# ---------------- DATA COVERAGE ----------------

st.divider()
st.subheader("District data coverage")

st.write(
    "District-wise datasets currently contain only the years available in the "
    "combined CSV files. The historical summary covers 2015–2025, but "
    "district-wise data for 2015–2023 still needs to be extracted and verified "
    "from the original memorandums."
)

# ---------------- DISTRICT RISK & RESOURCE PLANNING ----------------

st.divider()
render_flood_risk_planner()

st.divider()
render_agent_dashboard()



import streamlit.components.v1 as components
from pathlib import Path

st.divider()
st.header("Historical Rainfall Before Flood Events")
st.caption(
    "Exploratory analysis using Guwahati rainfall estimates. "
    "These results do not represent all Assam districts."
)

rainfall_chart_path = (
    Path(__file__).resolve().parent
    / "reports"
    / "rainfall_vs_flood_impact.html"
)

if rainfall_chart_path.exists():
    chart_html = rainfall_chart_path.read_text(encoding="utf-8")
    components.html(chart_html, height=650, scrolling=True)
else:
    st.warning(
        "Rainfall chart not found. Run "
        "python .\\src\\plot_rainfall_impact.py first."
    )


# ---------------- PROJECT OVERVIEW AND FUTURE SCOPE ----------------

st.divider()
st.header("Project Overview and Future Scope")

with st.expander("1. Problem Statement", expanded=True):
    st.write(
        "Floods frequently affect districts across Assam, causing "
        "damage to villages, infrastructure, agriculture and livelihoods. "
        "This project explores how historical flood information and "
        "rainfall data can support district-wise preparedness planning."
    )

with st.expander("2. Project Objectives"):
    st.markdown("""
    - Analyse historical flood events in Assam.
    - Study rainfall patterns before recorded flood events.
    - Assess historical district-wise flood impacts.
    - Generate preparedness and resource recommendations.
    - Demonstrate a coordinated multi-agent workflow.
    """)

with st.expander("3. Technologies Used"):
    st.markdown("""
    - **Python:** Core programming language.
    - **Pandas and NumPy:** Data processing and analysis.
    - **Plotly:** Interactive data visualisation.
    - **Streamlit:** Interactive web dashboard.
    - **Rule-based Python agents:** Coordinated flood analysis
      and preparedness recommendations.
    """)

with st.expander("4. How the Five Agents Work"):
    st.markdown("""
    1. **Data Agent:** Loads historical district and rainfall data.
    2. **Flood Analysis Agent:** Analyses historical rainfall events.
    3. **District Assessment Agent:** Assesses reported district impacts.
    4. **Resource Recommendation Agent:** Suggests preparedness actions.
    5. **Coordinator Agent:** Organises the workflow and combines outputs.
    """)

with st.expander("5. Current Limitations"):
    st.markdown("""
    - Rainfall analysis currently uses Guwahati data.
    - District-level live rainfall and river-level data are not integrated.
    - The current workflow is rule-based, not an autonomous LLM system.
    - The system is not a validated real-time flood prediction model.
    - Recommendations require review by disaster-management officials.
    """)

with st.expander("6. Future Scope"):
    st.markdown("""
    - Integrate district-wise rainfall monitoring.
    - Include river water levels and flood gauge observations.
    - Develop and validate district-level flood prediction models.
    - Add real-time weather and emergency alerts.
    - Improve resource planning using verified local availability.
    - Evaluate the system with historical and live operational data.
    """)

st.write("TEST: SYSTEM ARCHITECTURE SECTION REACHED")

with st.expander("7. System Architecture"):
    st.markdown("""
    ### Overall System Flow

    **1. Historical Data Sources**
    - Assam flood memorandums (2015–2025)
    - Historical district impact records
    - Guwahati historical rainfall data

    **2. Data Processing**
    - PDF text extraction and OCR
    - Data cleaning and preparation
    - Historical rainfall analysis

    **3. Analysis Modules**

    **A. Five-Agent Workflow**
    - Data Agent
    - Flood Analysis Agent
    - District Assessment Agent
    - Resource Recommendation Agent
    - Coordinator Agent

    **B. Machine Learning Module**
    - Historical flood impact classification
    - Decision Tree model
    - Retrospective model evaluation

    **4. Output and Presentation**
    - District-wise impact assessment
    - Preparedness and resource recommendations
    - Historical prediction demonstration
    - Streamlit dashboard
    """)

st.caption(
    "Academic prototype: designed to support historical analysis "
    "and preparedness planning, not to replace official flood warnings."
)


