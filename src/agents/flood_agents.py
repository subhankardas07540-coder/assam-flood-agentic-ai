
from pathlib import Path
import pandas as pd


# =========================================================
# PROJECT PATHS
# =========================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data" / "processed"
REPORT_DIR = PROJECT_ROOT / "reports"


# =========================================================
# AGENT 1: DATA AGENT
# =========================================================

class DataAgent:

    def collect_data(self):

        district_path = (
            DATA_DIR / "district_flood_history_2015_2025.csv"
        )

        rainfall_path = (
            REPORT_DIR / "rainfall_before_historical_flood_events.csv"
        )

        result = {
            "district_data": None,
            "rainfall_data": None,
            "messages": []
        }

        if district_path.exists():
            result["district_data"] = pd.read_csv(district_path)
            result["messages"].append(
                "District flood history loaded successfully."
            )
        else:
            result["messages"].append(
                "District flood history file not found."
            )

        if rainfall_path.exists():
            result["rainfall_data"] = pd.read_csv(rainfall_path)
            result["messages"].append(
                "Historical rainfall-event analysis loaded."
            )
        else:
            result["messages"].append(
                "Rainfall event report not found."
            )

        return result


# =========================================================
# AGENT 2: FLOOD ANALYSIS AGENT
# =========================================================

class FloodAnalysisAgent:

    def analyse(self, rainfall_data):

        if rainfall_data is None or rainfall_data.empty:
            return {
                "status": "Insufficient data",
                "events_analysed": 0,
                "findings": "No rainfall-event data available."
            }

        rainfall_columns = [
            col for col in rainfall_data.columns
            if "rainfall" in col.lower()
            or "precipitation" in col.lower()
        ]

        findings = {}

        for column in rainfall_columns:
            values = pd.to_numeric(
                rainfall_data[column],
                errors="coerce"
            ).dropna()

            if not values.empty:
                findings[column] = {
                    "average": round(values.mean(), 2),
                    "minimum": round(values.min(), 2),
                    "maximum": round(values.max(), 2)
                }

        return {
            "status": "Historical analysis available",
            "events_analysed": len(rainfall_data),
            "findings": findings,
            "limitation": (
                "Historical rainfall analysis is not a validated "
                "live flood prediction."
            )
        }


# =========================================================
# AGENT 3: DISTRICT ASSESSMENT AGENT
# =========================================================

class DistrictAssessmentAgent:

    def assess(self, district_data):

        if district_data is None or district_data.empty:
            return pd.DataFrame()

        required = [
            "year",
            "district",
            "population_affected"
        ]

        if not all(col in district_data.columns for col in required):
            return pd.DataFrame()

        df = district_data.copy()

        df["year"] = pd.to_numeric(df["year"], errors="coerce")
        df["population_affected"] = pd.to_numeric(
            df["population_affected"],
            errors="coerce"
        )

        df = df.dropna(subset=["district", "year"])

        if df.empty:
            return pd.DataFrame()

        results = []

        for district, group in df.groupby("district"):

            reported = group.dropna(subset=["population_affected"])

            historical_total = group["population_affected"].sum(
                min_count=1
            )

            years_reported = reported["year"].nunique()

            if reported.empty:
                latest_year = None
                latest_population = float("nan")
            else:
                latest_row = reported.sort_values("year").iloc[-1]
                latest_year = int(latest_row["year"])
                latest_population = latest_row["population_affected"]

            results.append({
                "district": district,
                "population_affected": historical_total,
                "latest_reporting_year": latest_year,
                "latest_reported_population_affected": latest_population,
                "years_with_reported_population": int(years_reported),
                "planning_priority": self._priority(latest_population),
                "data_verification_status": (
                    "Status not specified"
                    if "data_status" not in group.columns
                    or group["data_status"].isna().all()
                    else "; ".join(
                        sorted(group["data_status"].dropna().astype(str).unique())
                    )
                ),
                "zero_population_flag": (
                    "Review recorded zero"
                    if pd.notna(latest_population) and latest_population == 0
                    else "Not flagged"
                )
            })

        assessment = pd.DataFrame(results)

        return assessment.sort_values(
            "latest_reported_population_affected",
            ascending=False,
            na_position="last"
        )

    @staticmethod
    def _priority(value):

        if pd.isna(value):
            return "Insufficient data"

        if value >= 100000:
            return "Priority for review"

        if value >= 25000:
            return "Standard review"

        return "Further review"


# =========================================================
# AGENT 4: RESOURCE RECOMMENDATION AGENT
# =========================================================

class ResourceRecommendationAgent:

    def recommend(self, priority):

        recommendations = {
            "Priority for review": [
                "Review rescue boat availability",
                "Review evacuation routes",
                "Check emergency shelters",
                "Check food and drinking-water stocks",
                "Review medical and first-aid supplies",
                "Coordinate with district disaster officials"
            ],

            "Standard review": [
                "Review vulnerable villages",
                "Check shelter capacity",
                "Review emergency communication",
                "Check essential relief supplies"
            ],

            "Further review": [
                "Maintain basic emergency supplies",
                "Review local evacuation information",
                "Monitor official flood advisories"
            ],

            "Insufficient data": [
                "Collect verified district-level flood records",
                "Confirm vulnerable locations with local authorities",
                "Avoid automatic resource allocation without evidence"
            ]
        }

        return recommendations.get(
            priority,
            recommendations["Insufficient data"]
        )


# =========================================================
# AGENT 5: COORDINATOR AGENT
# =========================================================

class CoordinatorAgent:

    def __init__(self):

        self.data_agent = DataAgent()
        self.flood_agent = FloodAnalysisAgent()
        self.district_agent = DistrictAssessmentAgent()
        self.resource_agent = ResourceRecommendationAgent()

    def run(self):

        # Step 1: Collect available data.
        data = self.data_agent.collect_data()

        # Step 2: Analyse historical rainfall.
        rainfall_result = self.flood_agent.analyse(
            data["rainfall_data"]
        )

        # Step 3: Assess districts.
        district_result = self.district_agent.assess(
            data["district_data"]
        )

        # Step 4: Generate recommendations.
        recommendations = []

        if not district_result.empty:

            for _, row in district_result.iterrows():

                priority = row["planning_priority"]

                recommendations.append({
                    "district": row["district"],
                    "reported_population_affected":
                        row["population_affected"],
                    "planning_priority": priority,
                    "recommended_actions":
                        self.resource_agent.recommend(priority)
                })

        # Step 5: Return combined results.
        return {
            "data_messages": data["messages"],
            "rainfall_analysis": rainfall_result,
            "district_assessment": district_result,
            "resource_recommendations": recommendations
        }
