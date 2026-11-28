"""Presentation-ready dashboard for the Event Seating Planner evaluation.

Run the project with: python -m streamlit run app.py
Place this file at: pages/1_Evaluation_Results.py
Keep evaluation_results.csv in the main project folder.
"""

from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st


# -----------------------------------------------------------------------------
# PAGE SETTINGS
# -----------------------------------------------------------------------------

st.set_page_config(
    page_title="Evaluation Results | Event Seating Planner",
    page_icon="📊",
    layout="wide",
)

ALGORITHMS = ["Greedy", "Backtracking", "MRV + FC"]
COLORS = ["#64748B", "#6366F1", "#0F9D8A"]
COLOR_SCALE = alt.Scale(domain=ALGORITHMS, range=COLORS)

st.markdown(
    """
    <style>
        .block-container {
            max-width: 1380px;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }
        .report-hero {
            background: linear-gradient(120deg, #1C285D 0%, #4F5BD5 100%);
            color: #FFFFFF;
            border-radius: 18px;
            padding: 30px 36px;
            margin-bottom: 24px;
        }
        .report-eyebrow {
            font-size: 15px;
            font-weight: 700;
            letter-spacing: 1.2px;
            opacity: 0.85;
            text-transform: uppercase;
        }
        .report-title {
            font-size: clamp(34px, 3vw, 48px);
            font-weight: 800;
            line-height: 1.15;
            margin: 8px 0 12px;
        }
        .report-subtitle {
            font-size: 18px;
            line-height: 1.55;
            opacity: 0.92;
            max-width: 900px;
        }
        .metric-card {
            background: #F7F8FC;
            border: 1px solid #E2E8F0;
            border-radius: 14px;
            padding: 18px 20px;
            min-height: 115px;
        }
        .metric-number {
            color: #1C285D;
            font-size: 36px;
            line-height: 1.1;
            font-weight: 800;
            margin-bottom: 8px;
        }
        .metric-label {
            color: #475569;
            font-size: 15px;
            font-weight: 600;
        }
        .chart-heading {
            font-size: 25px;
            font-weight: 750;
            margin: 26px 0 6px;
        }
        .chart-description {
            color: #64748B;
            font-size: 17px;
            line-height: 1.5;
            margin-bottom: 12px;
        }
        .finding {
            border-left: 4px solid #4F5BD5;
            background: #F3F5FF;
            color: #243159;
            border-radius: 0 10px 10px 0;
            padding: 14px 18px;
            margin: 10px 0 24px;
            font-size: 16px;
            line-height: 1.5;
        }
        div[data-testid="stTabs"] button {
            font-size: 17px;
            font-weight: 650;
        }
        /* Keep the chart text readable on a projected classroom screen. */
        .stCaption { font-size: 15px; }
    </style>
    """,
    unsafe_allow_html=True,
)


# -----------------------------------------------------------------------------
# LOAD AND CHECK THE REAL EXPERIMENT RESULTS
# -----------------------------------------------------------------------------

csv_path = Path(__file__).resolve().parent.parent / "evaluation_results.csv"

if not csv_path.exists():
    st.error("Could not find evaluation_results.csv in the main project folder.")
    st.stop()

try:
    df = pd.read_csv(csv_path)
except Exception as error:
    st.error(f"Could not read evaluation_results.csv: {error}")
    st.stop()

required_columns = {
    "guests", "level", "seed", "algorithm", "mode", "valid",
    "preferences", "total_preferences", "attempts", "time", "timed_out",
}
missing_columns = required_columns - set(df.columns)
if missing_columns:
    st.error("Missing CSV columns: " + ", ".join(sorted(missing_columns)))
    st.stop()

if df.empty:
    st.warning("The evaluation file is empty.")
    st.stop()

# Handle both actual booleans and text values from a CSV file.
df["valid"] = df["valid"].astype(str).str.strip().str.lower().eq("true")
df["timed_out"] = df["timed_out"].astype(str).str.strip().str.lower().eq("true")

for column in ["guests", "seed", "preferences", "total_preferences", "attempts", "time"]:
    df[column] = pd.to_numeric(df[column], errors="coerce")

if df[["guests", "seed", "preferences", "total_preferences", "attempts", "time"]].isna().any().any():
    st.error("The CSV contains invalid numbers. Please check the saved results.")
    st.stop()

# Preference quality is measured only when the complete seating plan is valid.
df["preference_rate"] = (
    df["preferences"] / df["total_preferences"].replace(0, float("nan")) * 100
)
df.loc[~df["valid"], "preference_rate"] = float("nan")

num_runs = len(df)
num_scenarios = len(df[["guests", "level", "seed"]].drop_duplicates())
num_valid = int(df["valid"].sum())


def style_chart(chart):
    """Give all charts the same readable fonts and clean styling."""
    return (
        chart
        .configure_view(stroke=None)
        .configure_axis(
            labelFontSize=16,
            titleFontSize=16,
            titlePadding=12,
            gridColor="#E2E8F0",
            domain=False,
            tickSize=0,
        )
        .configure_legend(
            labelFontSize=16,
            symbolSize=220,
            orient="bottom",
            title=None,
            offset=16,
        )
    )


def metric_card(column, number, label):
    column.markdown(
        f'<div class="metric-card">'
        f'<div class="metric-number">{number}</div>'
        f'<div class="metric-label">{label}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def section_title(title, description):
    st.markdown(
        f'<div class="chart-heading">{title}</div>'
        f'<div class="chart-description">{description}</div>',
        unsafe_allow_html=True,
    )


# -----------------------------------------------------------------------------
# PAGE HEADER
# -----------------------------------------------------------------------------

st.markdown(
    """
    <div class="report-hero">
        <div class="report-eyebrow">AAIN-7001 · Final Project · Fall 2026</div>
        <div class="report-title">Evaluation Results</div>
        <div class="report-subtitle">
            How do Greedy, Backtracking, and MRV + Forward Checking compare
            in finding valid seating plans and satisfying guest preferences?
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

m1, m2, m3, m4 = st.columns(4, gap="medium")
metric_card(m1, f"{num_runs}", "Algorithm runs")
metric_card(m2, f"{num_scenarios}", "Feasible scenarios")
metric_card(m3, f"{num_valid}", "Valid solutions found")
metric_card(m4, "10 s", "Time limit per run")

st.caption(
    "Synthetic feasible scenarios: 12, 24, and 36 guests; Low, Medium, and High "
    "constraint levels; seeds 42, 43, and 44. Infeasible tests were run separately."
)

presentation_tab, experiments_tab = st.tabs(
    ["📊 Presentation Overview", "🔎 Explore All Experiments"]
)


# -----------------------------------------------------------------------------
# PRESENTATION OVERVIEW
# -----------------------------------------------------------------------------

with presentation_tab:

    # CHART 1: Can each algorithm find a valid solution as the event grows?
    section_title(
        "01 / Reliability as events get larger",
        "Find First Valid mode · Share of scenarios where a complete seating plan "
        "satisfies every hard constraint.",
    )

    first = df[df["mode"] == "first_valid"]
    success = (
        first.groupby(["guests", "algorithm"], as_index=False)
        .agg(solved=("valid", "sum"), runs=("valid", "size"))
    )
    success["rate"] = success["solved"] / success["runs"] * 100

    reliability = (
        alt.Chart(success)
        .mark_line(point=alt.OverlayMarkDef(filled=True, size=160), strokeWidth=4)
        .encode(
            x=alt.X(
                "guests:O", title="Number of guests", sort=[12, 24, 36],
                axis=alt.Axis(labelAngle=0),
            ),
            y=alt.Y(
                "rate:Q", title="Valid seating plans (%)",
                scale=alt.Scale(domain=[0, 100]),
                axis=alt.Axis(values=[0, 25, 50, 75, 100]),
            ),
            color=alt.Color("algorithm:N", scale=COLOR_SCALE, sort=ALGORITHMS),
            tooltip=[
                alt.Tooltip("algorithm:N", title="Algorithm"),
                alt.Tooltip("guests:O", title="Guests"),
                alt.Tooltip("solved:Q", title="Solved"),
                alt.Tooltip("runs:Q", title="Scenarios"),
                alt.Tooltip("rate:Q", title="Success rate (%)", format=".1f"),
            ],
        )
        .properties(height=380)
    )
    st.altair_chart(style_chart(reliability), width="stretch", theme=None)

    first_totals = first.groupby("algorithm")["valid"].agg(["sum", "count"])
    if all(a in first_totals.index for a in ALGORITHMS):
        mrv_solved = int(first_totals.loc["MRV + FC", "sum"])
        mrv_total = int(first_totals.loc["MRV + FC", "count"])
        greedy_solved = int(first_totals.loc["Greedy", "sum"])
        greedy_total = int(first_totals.loc["Greedy", "count"])
        st.markdown(
            f'<div class="finding"><strong>Key finding:</strong> '
            f'MRV + FC found a valid solution in <strong>{mrv_solved}/{mrv_total}</strong> '
            f'First Valid runs, compared with <strong>{greedy_solved}/{greedy_total}</strong> '
            f'for the Greedy First-Fit baseline.</div>',
            unsafe_allow_html=True,
        )

    # CHART 2: The quality of valid solutions in Optimize mode.
    section_title(
        "02 / How many preferences are satisfied?",
        "Optimize mode · Average percentage of soft preferences satisfied, "
        "calculated ONLY among valid seating plans.",
    )

    optimized = df[(df["mode"] == "optimize") & (df["valid"])].copy()
    quality = (
        optimized.groupby(["guests", "algorithm"], as_index=False)
        .agg(average_rate=("preference_rate", "mean"), solved=("valid", "size"))
    )
    quality["label"] = quality["average_rate"].round(0).astype(int).astype(str) + "%"

    quality_base = alt.Chart(quality).encode(
        x=alt.X(
            "guests:O", title="Number of guests", sort=[12, 24, 36],
            axis=alt.Axis(labelAngle=0),
        ),
        xOffset=alt.XOffset("algorithm:N", sort=ALGORITHMS),
        y=alt.Y(
            "average_rate:Q", title="Preferences satisfied (%)",
            scale=alt.Scale(domain=[0, 110]),
            axis=alt.Axis(values=[0, 25, 50, 75, 100]),
        ),
        color=alt.Color("algorithm:N", scale=COLOR_SCALE, sort=ALGORITHMS),
        tooltip=[
            alt.Tooltip("algorithm:N", title="Algorithm"),
            alt.Tooltip("guests:O", title="Guests"),
            alt.Tooltip("average_rate:Q", title="Avg. preferences (%)", format=".1f"),
            alt.Tooltip("solved:Q", title="Valid runs included"),
        ],
    )

    quality_bars = quality_base.mark_bar(
        size=54, cornerRadiusTopLeft=6, cornerRadiusTopRight=6,
    )
    quality_labels = quality_base.mark_text(
        dy=-12, fontSize=15, fontWeight="bold", color="#273449",
    ).encode(text=alt.Text("label:N"))

    st.altair_chart(
        style_chart((quality_bars + quality_labels).properties(height=360)),
        width="stretch", theme=None,
    )
    st.markdown(
        '<div class="finding"><strong>How to read this:</strong> '
        'A higher bar means better preference satisfaction <em>among solved cases</em>. '
        'A method can have a high quality score but still fail to find valid '
        'solutions in other runs. Always consider Chart 1 as well.</div>',
        unsafe_allow_html=True,
    )

    # CHART 3: Runtime trade-off on a logarithmic axis.
    section_title(
        "03 / What happens to execution time?",
        "Optimize mode · Median duration of all runs at each event size. "
        "The vertical axis is logarithmic, so milliseconds and 10-second "
        "timeouts can be shown together.",
    )

    optimize_all = df[df["mode"] == "optimize"]
    runtime = (
        optimize_all.groupby(["guests", "algorithm"], as_index=False)
        .agg(
            median_time=("time", "median"),
            timeouts=("timed_out", "sum"),
            runs=("time", "size"),
        )
    )
    # A log axis cannot show zero; recorded timings should always be positive.
    runtime["median_time"] = runtime["median_time"].clip(lower=0.000001)
    runtime["time_label"] = runtime["median_time"].apply(
        lambda t: f"{t * 1000:.2f} ms" if t < 1 else f"{t:.2f} s"
    )

    time_chart = (
        alt.Chart(runtime)
        .mark_line(point=alt.OverlayMarkDef(filled=True, size=160), strokeWidth=4)
        .encode(
            x=alt.X(
                "guests:O", title="Number of guests", sort=[12, 24, 36],
                axis=alt.Axis(labelAngle=0),
            ),
            y=alt.Y(
                "median_time:Q", title="Median time (seconds, log scale)",
                scale=alt.Scale(type="log", domain=[0.00005, 12]),
                axis=alt.Axis(values=[0.0001, 0.001, 0.01, 0.1, 1, 10], format="~g"),
            ),
            color=alt.Color("algorithm:N", scale=COLOR_SCALE, sort=ALGORITHMS),
            tooltip=[
                alt.Tooltip("algorithm:N", title="Algorithm"),
                alt.Tooltip("guests:O", title="Guests"),
                alt.Tooltip("time_label:N", title="Median time"),
                alt.Tooltip("timeouts:Q", title="Timed-out runs"),
                alt.Tooltip("runs:Q", title="Total runs"),
            ],
        )
        .properties(height=370)
    )
    st.altair_chart(style_chart(time_chart), width="stretch", theme=None)
    st.caption(
        "Runtime includes unsuccessful runs and timeouts. A quick failure is not "
        "the same as quickly finding a valid solution; use the reliability chart "
        "when comparing speed."
    )

    with st.expander("Methodology and limitations"):
        st.markdown(
            """
            **Experimental setup.** The same synthetic scenario is used for every
            algorithm and mode in each (guest count, constraint level, seed)
            combination. A 10-second search limit is used for the search methods;
            basic Greedy First-Fit finishes without an internal time-limit check.

            **Important distinctions.** Greedy in *First Valid* is basic First-Fit.
            In *Optimize*, it uses randomized new attempts and preference-aware
            table ordering. This is more than simply extending the runtime of
            the original First-Fit baseline.

            **Interpretation.** Preference percentages exclude runs with no valid
            solution. A timeout means the search did not finish, not that the
            scenario is impossible. Attempts are not identical units of work
            across algorithms because MRV + FC also performs domain checks.

            **Scope.** These are 27 synthetic feasible scenarios using three seeds.
            The three deliberately infeasible test cases were evaluated
            separately and are not included in these graphs.
            """
        )


# -----------------------------------------------------------------------------
# EXPLORE ALL EXPERIMENTS
# -----------------------------------------------------------------------------

with experiments_tab:
    st.markdown('<div class="chart-heading">Explore the individual runs</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="chart-description">Filter and inspect the saved experiments. '
        'This page reads the CSV; it does not rerun any algorithm.</div>',
        unsafe_allow_html=True,
    )

    c1, c2, c3, c4 = st.columns(4, gap="medium")
    sizes = sorted(df["guests"].astype(int).unique().tolist())
    levels = sorted(df["level"].astype(str).unique().tolist())

    chosen_size = c1.selectbox("Event size", ["All"] + sizes)
    chosen_level = c2.selectbox("Constraint level", ["All"] + levels)
    chosen_mode = c3.selectbox("Search mode", ["All", "first_valid", "optimize"])
    chosen_algorithm = c4.selectbox("Algorithm", ["All"] + ALGORITHMS)

    filtered = df.copy()
    if chosen_size != "All":
        filtered = filtered[filtered["guests"] == chosen_size]
    if chosen_level != "All":
        filtered = filtered[filtered["level"] == chosen_level]
    if chosen_mode != "All":
        filtered = filtered[filtered["mode"] == chosen_mode]
    if chosen_algorithm != "All":
        filtered = filtered[filtered["algorithm"] == chosen_algorithm]

    def outcome(row):
        if row["valid"]:
            return "Solved (limit)" if row["timed_out"] else "Solved"
        if row["timed_out"]:
            return "Timeout"
        if row["algorithm"] == "Greedy":
            return "Failed"
        return "No solution"

    display = filtered.copy()
    display["result"] = display.apply(outcome, axis=1)
    display["preferences_display"] = display.apply(
        lambda row: f"{int(row['preferences'])}/{int(row['total_preferences'])}"
        if row["valid"] else "—",
        axis=1,
    )

    display = display[[
        "guests", "level", "seed", "algorithm", "mode", "result",
        "preferences_display", "attempts", "time", "timed_out",
    ]].rename(columns={
        "guests": "Guests",
        "level": "Level",
        "seed": "Seed",
        "algorithm": "Algorithm",
        "mode": "Mode",
        "result": "Result",
        "preferences_display": "Preferences",
        "attempts": "Attempts",
        "time": "Time (s)",
        "timed_out": "Timed out",
    })

    st.markdown(f"**{len(display)} runs shown**")
    st.dataframe(
        display,
        width="stretch",
        hide_index=True,
        column_config={
            "Time (s)": st.column_config.NumberColumn(format="%.6f"),
            "Attempts": st.column_config.NumberColumn(format="%d"),
        },
    )

    st.download_button(
        "Download filtered results as CSV",
        data=display.to_csv(index=False).encode("utf-8"),
        file_name="filtered_evaluation_results.csv",
        mime="text/csv",
    )
