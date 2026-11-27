import pandas as pd
import plotly.express as px
from pathlib import Path

INPUT_FILE = Path(
    "reports/rainfall_before_historical_flood_events.csv"
)
OUTPUT_FILE = Path(
    "reports/rainfall_vs_flood_impact.html"
)


def main():
    if not INPUT_FILE.exists():
        print(f"Input file not found: {INPUT_FILE}")
        return

    df = pd.read_csv(INPUT_FILE)

    df["rainfall_7d_before_mm"] = pd.to_numeric(
        df["rainfall_7d_before_mm"], errors="coerce"
    )
    df["villages_affected"] = pd.to_numeric(
        df["villages_affected"], errors="coerce"
    )

    plot_df = df.dropna(
        subset=["rainfall_7d_before_mm", "villages_affected"]
    ).copy()

    if plot_df.empty:
        print("No complete rainfall and impact records found.")
        return

    fig = px.scatter(
        plot_df,
        x="rainfall_7d_before_mm",
        y="villages_affected",
        color="year",
        hover_data=["event_name", "start_date"],
        title=(
            "Guwahati 7-Day Rainfall Before Historical "
            "Assam Flood Events"
        ),
        labels={
            "rainfall_7d_before_mm": "Rainfall in previous 7 days (mm)",
            "villages_affected": "Reported villages affected",
            "year": "Year",
        },
    )

    fig.update_layout(
        template="plotly_white",
        xaxis_title="7-day rainfall before event (mm)",
        yaxis_title="Villages affected (reported)",
    )

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    fig.write_html(str(OUTPUT_FILE))

    print("Events plotted:", len(plot_df))
    print("Chart saved to:", OUTPUT_FILE.resolve())
    print(
        "Note: Guwahati rainfall is not representative "
        "of every Assam district."
    )


if __name__ == "__main__":
    main()