
from pathlib import Path

import pandas as pd
import streamlit as st


# ---------------------------------------------------------
# Project paths and dataset
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "district_flood_history_2015_2025.csv"
)


# ---------------------------------------------------------
# Source-status classification
# ---------------------------------------------------------

def classify_source_status(value):
    """
    Classify the reliability/status of a source description.

    Important:
    Check unverified/review terms BEFORE checking verified,
    so that 'unverified' is never incorrectly labelled verified.
    """

    if pd.isna(value) or not str(value).strip():
        return "Status not specified"

    status = str(value).strip().lower()

    review_terms = [
        "unverified",
        "needs_review",
        "needs review",
        "review_required",
        "review required",
        "ocr_extracted",
        "ocr extracted",
        "not verified",
        "pending review",
    ]

    if any(term in status for term in review_terms):
        return "Needs review / unverified"

    verified_terms = [
        "verified",
        "official",
        "transcribed_from_official_table",
        "transcribed from official table",
    ]

    if any(term in status for term in verified_terms):
        return "Verified / official transcription"

    return "Status not specified"


# ---------------------------------------------------------
# Load and prepare data
# ---------------------------------------------------------

@st.cache_data
def load_district_data():
    if not DATA_PATH.exists():
        raise FileNotFoundError(
            f"District history file not found: {DATA_PATH}"
        )

    df = pd.read_csv(DATA_PATH)

    required_columns = [
        "year",
        "district",
        "villages_affected",
        "population_affected",
        "flood_deaths",
        "urban_flood_deaths",
        "landslide_deaths",
        "data_status",
    ]

    missing_columns = [
        col for col in required_columns if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            "Required columns are missing: "
            + ", ".join(missing_columns)
        )

    # Convert numeric columns while preserving missing values.
    numeric_columns = [
        "year",
        "villages_affected",
        "population_affected",
        "flood_deaths",
        "urban_flood_deaths",
        "landslide_deaths",
    ]

    for col in numeric_columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["district"] = df["district"].astype("string").str.strip()

    df["source_status"] = df["data_status"].apply(
        classify_source_status
    )

    return df


# ---------------------------------------------------------
# Historical district planning table
# ---------------------------------------------------------

def build_district_summary(df):
    metrics = [
        "villages_affected",
        "population_affected",
        "flood_deaths",
        "urban_flood_deaths",
        "landslide_deaths",
    ]

    summary = (
        df.groupby("district", dropna=True)[metrics]
        .agg(lambda values: values.sum(min_count=1))
        .reset_index()
    )

    # Count how many years have reported population values.
    reporting_years = (
        df.dropna(subset=["population_affected"])
        .groupby("district")["year"]
        .nunique()
        .rename("population_reporting_years")
    )

    summary = summary.merge(
        reporting_years,
        on="district",
        how="left",
    )

    summary["population_reporting_years"] = (
        summary["population_reporting_years"]
        .fillna(0)
        .astype(int)
    )

    # Planning categories use reported historical population impact.
    # They are NOT predictions of future flood risk.
    def priority_category(value):
        if pd.isna(value):
            return "Insufficient data"
        if value >= 100000:
            return "Priority for review"
        if value >= 25000:
            return "Standard review"
        return "Further review"

    summary["planning_priority"] = summary[
        "population_affected"
    ].apply(priority_category)

    return summary.sort_values(
        by="population_affected",
        ascending=False,
        na_position="last",
    )


# ---------------------------------------------------------
# Main Streamlit component
# ---------------------------------------------------------

def render_flood_risk_planner():
    st.header("District-Wise Flood Resource Planning")

    st.markdown(
        """
        This module uses available historical district-level flood
        records to support preliminary resource planning.

        The planning priorities are based on reported historical
        population affected. They are not live flood-risk predictions
        or validated early-warning outputs.
        """
    )

    try:
        df = load_district_data()
    except Exception as error:
        st.error(f"Unable to load district data: {error}")
        return

    if df.empty:
        st.warning("The district history dataset is empty.")
        return

    summary = build_district_summary(df)

    # -----------------------------------------------------
    # Data quality overview
    # -----------------------------------------------------

    st.subheader("1. Data Quality Overview")

    status_counts = (
        df["source_status"]
        .value_counts(dropna=False)
        .rename_axis("Source status")
        .reset_index(name="Records")
    )

    st.dataframe(
        status_counts,
        use_container_width=True,
        hide_index=True,
    )

    st.caption(
        "Records with missing values remain missing. "
        "A missing value does not mean zero impact."
    )

    # -----------------------------------------------------
    # Historical district summary
    # -----------------------------------------------------

    st.subheader("2. Historical District Impact")

    display_columns = [
        "district",
        "villages_affected",
        "population_affected",
        "flood_deaths",
        "urban_flood_deaths",
        "landslide_deaths",
        "population_reporting_years",
        "planning_priority",
    ]

    display_df = summary[display_columns].copy()

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
    )

    st.caption(
        "District totals are sums of available reported records "
        "across the years in the dataset. They should not be "
        "interpreted as complete totals where records are missing."
    )

    # -----------------------------------------------------
    # District selection
    # -----------------------------------------------------

    st.subheader("3. Select a District")

    districts = sorted(
        df["district"].dropna().unique().tolist()
    )

    if not districts:
        st.warning("No district names are available.")
        return

    selected_district = st.selectbox(
        "Choose a district",
        districts,
    )

    district_records = df[
        df["district"] == selected_district
    ].sort_values("year")

    district_summary = summary[
        summary["district"] == selected_district
    ]

    if district_summary.empty:
        st.warning("No summary information is available.")
        return

    selected_row = district_summary.iloc[0]

    st.markdown(f"**District: {selected_district}**")

    col1, col2 = st.columns(2)

    with col1:
        population = selected_row["population_affected"]

        st.metric(
            "Reported historical population affected",
            (
                f"{population:,.0f}"
                if pd.notna(population)
                else "Not reported"
            ),
        )

    with col2:
        villages = selected_row["villages_affected"]

        st.metric(
            "Reported historical villages affected",
            (
                f"{villages:,.0f}"
                if pd.notna(villages)
                else "Not reported"
            ),
        )

    st.write("**Year-wise records**")

    year_columns = [
        "year",
        "villages_affected",
        "population_affected",
        "flood_deaths",
        "urban_flood_deaths",
        "landslide_deaths",
        "data_status",
        "source_status",
    ]

    st.dataframe(
        district_records[year_columns],
        use_container_width=True,
        hide_index=True,
    )

    # -----------------------------------------------------
    # Resource allocation checklist
    # -----------------------------------------------------

    st.subheader("4. Resource Allocation Checklist")

    st.write(
        "Use this checklist during district-level preparedness "
        "and resource planning. It is a planning aid, not an "
        "automated allocation decision."
    )

    resources = [
        "Identify vulnerable villages",
        "Review evacuation routes",
        "Check availability of rescue boats",
        "Check availability of life jackets",
        "Review shelter and relief-camp capacity",
        "Check food and drinking-water stocks",
        "Review medical and first-aid supplies",
        "Identify emergency communication requirements",
        "Coordinate with district disaster-management officials",
    ]

    completed_resources = []

    for resource in resources:
        is_completed = st.checkbox(
            resource,
            key=f"resource_{selected_district}_{resource}",
        )

        if is_completed:
            completed_resources.append(resource)

    st.divider()
    st.subheader("Preparedness Checklist Summary")

    total_resources = len(resources)
    completed_count = len(completed_resources)
    pending_count = total_resources - completed_count

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Tasks", total_resources)
    col2.metric("Completed", completed_count)
    col3.metric("Pending", pending_count)

    if completed_count == total_resources:
        st.success("All preparedness checklist tasks have been reviewed.")
    elif completed_count > 0:
        st.info(f"{completed_count} of {total_resources} tasks marked as reviewed.")
    else:
        st.warning("No preparedness tasks have been marked as reviewed yet.")

    if completed_resources:
        with st.expander("View completed tasks"):
            for task in completed_resources:
                st.write(f"✓ {task}")

    pending_resources = [
        resource for resource in resources
        if resource not in completed_resources
    ]

    if pending_resources:
        with st.expander("View pending tasks"):
            for task in pending_resources:
                st.write(f"○ {task}")

    # -----------------------------------------------------
    # Disclaimer
    # -----------------------------------------------------

    st.subheader("5. Important Limitations")

    st.warning(
        """
        - Historical impact does not guarantee future flood impact.
        - Missing values have not been replaced with zero.
        - District reporting coverage differs across years.
        - Planning priorities are based on reported historical
          population affected.
        - This module does not currently use live river levels,
          district-level rainfall forecasts, or real-time sensor data.
        - Resource decisions must be reviewed by authorised
          disaster-management personnel.
        """
    )
