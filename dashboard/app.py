"""Interactive view of the verified Night Owl dataset."""
from pathlib import Path
import sys
import duckdb
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from analysis.schedule import WEEKDAYS, optimize_schedule, prepare_nights, replay, summary as schedule_summary
from analysis.ask_data import load_answers, respond
st.set_page_config(
    page_title="Night Owl | Zippto Analytics",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.markdown(
    """
    <style>
      .stApp {background: #EDF1F4; color: #14243A;}
      [data-testid="stHeader"] {background: #EDF1F4; border-bottom: 1px solid #D1D9E0;}
      [data-testid="stToolbar"] {color: #40556C;}
      .block-container {max-width: 1500px; padding-top: 2.5rem; padding-bottom: 4rem;}
      [data-testid="stSidebar"] {background: #E2E8ED; border-right: 1px solid #CDD6DE;}
      [data-testid="stSidebar"] * {color: #14243A;}
      [data-testid="stSidebar"] [data-baseweb="select"] > div,
      [data-testid="stSidebar"] [data-baseweb="select"] input {
        background: #F5F7F9 !important;
        color: #14243A !important;
      }
      [data-testid="stSidebar"] label {color: #40556C !important; font-weight: 600;}
      h1, h2, h3 {color: #14243A; letter-spacing: -0.025em;}
      h1 {font-weight: 750; margin-bottom: .15rem;}
      [data-testid="stMetric"] {
        background: #E1E7EC;
        border: 1px solid #CDD6DE;
        border-radius: 8px;
        padding: 1rem 1.1rem;
        box-shadow: none;
      }
      [data-testid="stMetricLabel"] {color: #45586B; font-size: .89rem;}
      [data-testid="stMetricValue"] {color: #14243A; font-weight: 700;}
      [data-testid="stExpander"] {
        background: #E3E9EE;
        border: 1px solid #CDD6DE;
        border-radius: 8px;
      }
      [data-baseweb="slider"] [role="slider"] {background: #355A78 !important; border-color: #355A78 !important;}
      div.stButton > button[kind="primary"] {background: #355A78;}
    </style>
    """,
    unsafe_allow_html=True,
)
st.title("Night Owl")
st.markdown("**Zippto delivery performance and unit economics**")
st.caption("Delivered orders since 28 September 2026 · Indian Standard Time · Amounts in INR")
con = duckdb.connect()
orders = con.execute("""
  SELECT city,store_id,order_date,order_hour,hour_band,experiment_group,
    gmv_inr,refund_inr,variable_contribution_inr,customer_id,
    delivered_mins<=promised_mins AS on_time
  FROM read_parquet(?)
""", [str(ROOT / "data/dashboard/orders.parquet")]).df()
stores = con.execute(
    "SELECT city,store_id,night_date,fixed_cost_inr,orders,contribution_inr "
    "FROM read_parquet(?)",
    [str(ROOT / "data/dashboard/nights.parquet")],
).df()
con.close()
st.sidebar.header("Filters")
city_choice = st.sidebar.selectbox("City", ["All cities", *sorted(orders.city.unique())])
period_choice = st.sidebar.selectbox("Order period", ["Day and night", "Day", "Night"])
group_choice = st.sidebar.selectbox(
    "Delivery fee experiment",
    ["Both groups", *sorted(orders.experiment_group.dropna().unique())],
    format_func=lambda value: value.replace("_", " ").title(),
)
weeks = sorted(((pd.to_datetime(orders.order_date)-pd.Timestamp("2026-09-28")).dt.days//7+1).unique())
week_start, week_end = st.sidebar.slider("Weeks since launch", min_value=int(min(weeks)), max_value=int(max(weeks)), value=(int(min(weeks)), int(max(weeks))))
cities = sorted(orders.city.unique()) if city_choice == "All cities" else [city_choice]
bands = ["day", "night"] if period_choice == "Day and night" else [period_choice.lower()]
groups = sorted(orders.experiment_group.dropna().unique()) if group_choice == "Both groups" else [group_choice]
selected_weeks = range(week_start, week_end + 1)
orders["week"] = (pd.to_datetime(orders.order_date)-pd.Timestamp("2026-09-28")).dt.days//7+1
view = orders[orders.city.isin(cities) & orders.hour_band.isin(bands) & orders.experiment_group.isin(groups) & orders.week.isin(selected_weeks)]
if view.empty:
    st.info("No delivered orders match the selected filters. Adjust the city, period, experiment group, or week.")
    st.stop()
count = len(view)
repeat = (view.groupby("customer_id").size().ge(2).mean()*100)
variable = view.variable_contribution_inr.sum()
selected_nights = stores[stores.city.isin(cities) & (((pd.to_datetime(stores.night_date)-pd.Timestamp("2026-09-28")).dt.days//7+1).isin(selected_weeks))]
fixed = selected_nights.fixed_cost_inr.sum() if "night" in bands and set(groups)==set(orders.experiment_group.dropna().unique()) else 0
margin = (variable-fixed)/count
cards = [*st.columns(3), *st.columns(3)]
for card,label,value in zip(cards,["Delivered orders","Gross merchandise value","Average order value","Contribution per order","Repeat customer rate","On-time delivery"],[f"{count:,}",f"₹{view.gmv_inr.sum():,.0f}",f"₹{view.gmv_inr.mean():,.0f}",f"₹{margin:,.2f}",f"{repeat:.1f}%",f"{view.on_time.mean()*100:.1f}%"]):
    card.metric(label,value)
if fixed == 0 and "night" in bands:
    st.caption("Contribution shown before shared night store costs for a selected experiment group.")
else:
    st.caption("Contribution includes the full fixed cost of selected store nights when both assignment groups are selected.")
summary = view.groupby(["week","city","hour_band"],as_index=False).agg(orders=("gmv_inr","size"),gmv=("gmv_inr","sum"),variable_contribution=("variable_contribution_inr","sum"))
st.subheader("Order volume by week")
chart_columns = st.columns(len(bands))
for column, band in zip(chart_columns, bands):
    with column:
        st.markdown(f"**{band.title()} orders**")
        chart = px.line(
            summary[summary.hour_band == band], x="week", y="orders", color="city", markers=True,
            labels={"week": "Week since launch", "orders": "Delivered orders", "city": "City"},
            color_discrete_map={"Bengaluru": "#244B6B", "Mumbai": "#52718E", "Gurugram": "#9A7754", "Hyderabad": "#6C6F82"},
            template="plotly_white",
        )
        chart.update_layout(
            paper_bgcolor="#F5F7F9", plot_bgcolor="#F5F7F9",
            font=dict(color="#34495E", size=13),
            margin=dict(l=35, r=20, t=20, b=35), legend_title_text="City",
            legend=dict(font=dict(color="#34495E"), title_font=dict(color="#34495E")),
            height=360,
        )
        chart.update_xaxes(showgrid=False, dtick=1, linecolor="#DCE5EC")
        chart.update_yaxes(gridcolor="#E8EEF3", zeroline=False, rangemode="tozero")
        st.plotly_chart(chart, width="stretch")
st.subheader("Store performance")
store = st.selectbox("Select a store", sorted(view.store_id.unique()))
st.dataframe(
    selected_nights[selected_nights.store_id==store][["night_date","orders","contribution_inr"]],
    column_config={
        "night_date": st.column_config.DateColumn("Night"),
        "orders": st.column_config.NumberColumn("Delivered orders"),
        "contribution_inr": st.column_config.NumberColumn("Contribution (INR)", format="₹%.2f"),
    },
    hide_index=True,
    width="stretch",
)
with st.expander("Unit economics by city and hour band"):
    unit_economics = pd.read_parquet(ROOT / "data/dashboard/city_hour_economics.parquet")
    st.dataframe(
        unit_economics[unit_economics.city.isin(cities)][
            ["city", "hour_band", "orders", "net_revenue_inr", "rider_cost_inr",
             "packaging_cost_inr", "store_cost_inr", "contribution_inr"]
        ],
        hide_index=True, width="stretch",
    )
    st.caption(
        "Since launch. This table is calculated on all delivered orders in each city "
        "and IST hour band. The night band includes fixed costs for zero-order nights."
    )
experiment_tab, schedule_tab, daytime_tab, forecast_tab, ask_tab = st.tabs(
    ["Fee experiment", "Schedule simulator", "Daytime ordering", "Demand forecast", "Ask the data"]
)
with experiment_tab:
    st.subheader("Free delivery versus control")
    weekly_experiment = pd.read_parquet(ROOT / "data/dashboard/experiment_weekly.parquet")
    experiment_chart = px.line(
        weekly_experiment, x="week", y="orders_per_assigned_user",
        color="experiment_group", markers=True,
        labels={
            "week": "Week since launch",
            "orders_per_assigned_user": "Night orders per assigned user",
            "experiment_group": "Assigned group",
        },
        color_discrete_map={"control": "#52718E", "free_delivery": "#244B6B"},
        template="plotly_white",
    )
    experiment_chart.update_layout(
        paper_bgcolor="#F5F7F9", plot_bgcolor="#F5F7F9",
        font=dict(color="#34495E", size=13),
        margin=dict(l=35, r=20, t=20, b=35), height=360,
    )
    experiment_chart.update_xaxes(dtick=1, showgrid=False)
    experiment_chart.update_yaxes(gridcolor="#E8EEF3", rangemode="tozero")
    st.plotly_chart(experiment_chart, width="stretch")
    st.markdown((ROOT / "report/experiment.md").read_text(encoding="utf-8"))
with schedule_tab:
    st.subheader("Night schedule simulator")
    st.caption(
        "Choose store opening nights using weeks 1–4. The same weekly rules are replayed "
        "on weeks 5–8. This scenario assumes an order on a closed night is lost unless "
        "you set a daytime shift share."
    )
    schedule_nights = prepare_nights(pd.read_parquet(ROOT / "data/dashboard/schedule_nights.parquet"))
    control_a, control_b = st.columns(2)
    with control_a:
        preset = st.radio("Starting schedule", ["Optimized schedule", "All stores open"], horizontal=True)
    with control_b:
        target = st.slider("Minimum training orders retained", 80, 100, 90, step=1) / 100
    if preset == "Optimized schedule":
        initial_rules = optimize_schedule(schedule_nights, target)
    else:
        initial_rules = optimize_schedule(schedule_nights, target).assign(open=True)
    grid = initial_rules.pivot(index="store_id", columns="weekday", values="open")
    grid = grid.reindex(columns=WEEKDAYS).reset_index()
    grid.insert(1, "city", grid["store_id"].map(stores.drop_duplicates("store_id").set_index("store_id")["city"]))
    edited_grid = st.data_editor(
        grid,
        column_config={
            "store_id": "Store",
            "city": "City",
            **{day: st.column_config.CheckboxColumn(day) for day in WEEKDAYS},
        },
        disabled=["store_id", "city"],
        hide_index=True,
        width="stretch",
        key=f"schedule_{preset}_{target:.2f}",
    )
    shift_percent = st.slider(
        "Closed-night orders assumed to shift to daytime",
        min_value=0, max_value=100, value=0, step=5,
    )
    daytime_margin = orders.loc[orders.hour_band == "day", "variable_contribution_inr"].mean()
    scenario_rules = edited_grid.melt(
        id_vars=["store_id", "city"], value_vars=WEEKDAYS,
        var_name="weekday", value_name="open",
    )
    scenario = replay(
        schedule_nights, scenario_rules, shift_percent / 100, daytime_margin,
    )
    scenario_summary = schedule_summary(scenario)
    holdout = scenario_summary.iloc[1]
    result_cards = st.columns(3)
    result_cards[0].metric("Weeks 5–8 contribution change", f"₹{holdout['Difference']:,.0f}")
    result_cards[1].metric("Weeks 5–8 orders retained", f"{holdout['Retained share']:.1%}")
    result_cards[2].metric("Weeks 5–8 orders at risk", f"{holdout['Orders at risk']:,}")
    display_summary = scenario_summary.copy()
    display_summary["Retained share"] *= 100
    st.dataframe(
        display_summary,
        column_config={
            "Retained share": st.column_config.NumberColumn("Retained share", format="%.1f%%"),
            "Baseline contribution": st.column_config.NumberColumn("Baseline contribution", format="₹%.0f"),
            "Scenario contribution": st.column_config.NumberColumn("Scenario contribution", format="₹%.0f"),
            "Difference": st.column_config.NumberColumn("Difference", format="₹%.0f"),
        },
        hide_index=True, width="stretch",
    )
    if holdout["Retained share"] < target:
        st.warning("The selected schedule missed the training retention target on weeks 5–8.")
    st.caption(
        f"Shifted orders receive ₹{daytime_margin:,.2f} each, the observed daytime variable "
        "contribution per order. The shift share is an assumption. Store closures and "
        "their customer effects were not observed."
    )
with daytime_tab:
    st.subheader("Daytime ordering")
    behavior = pd.read_parquet(ROOT / "data/dashboard/customer_behavior.parquet")
    cohorts = behavior.groupby("night_buyer", as_index=False).agg(
        assigned_users=("customer_id", "size"),
        before_launch=("pre_day", "mean"),
        after_launch=("post_day", "mean"),
    )
    cohorts["change"] = cohorts.after_launch - cohorts.before_launch
    cohorts["night_buyer"] = cohorts.night_buyer.map({
        True: "Night buyers", False: "Other assigned users"
    })
    st.dataframe(
        cohorts,
        column_config={
            "night_buyer": "Post-launch cohort",
            "assigned_users": "Assigned users",
            "before_launch": st.column_config.NumberColumn("Day orders/user before", format="%.3f"),
            "after_launch": st.column_config.NumberColumn("Day orders/user after", format="%.3f"),
            "change": st.column_config.NumberColumn("Change/user", format="%+.3f"),
        },
        hide_index=True, width="stretch",
    )
    st.caption(
        "Cohorts are defined by post-launch behavior and are descriptive. "
        "The randomized fee comparison and its uncertainty are in the analysis below."
    )
with forecast_tab:
    st.subheader("Four-week night demand forecast")
    history = pd.read_parquet(ROOT / "data/dashboard/night_weekly_history.parquet")
    forward = pd.read_parquet(ROOT / "data/dashboard/night_forecast.parquet")
    forecast_city = st.selectbox("Forecast city", sorted(history.city.unique()))
    observed = history[history.city == forecast_city][["week", "orders"]].assign(series="Observed")
    projected = (
        forward[forward.city == forecast_city][["week", "forecast_orders"]]
        .rename(columns={"forecast_orders": "orders"}).assign(series="Forecast")
    )
    forecast_chart = px.line(
        pd.concat([observed, projected], ignore_index=True),
        x="week", y="orders", color="series", markers=True,
        labels={"week": "Week since launch", "orders": "Night orders", "series": "Series"},
        color_discrete_map={"Observed": "#244B6B", "Forecast": "#9A7754"},
        template="plotly_white",
    )
    forecast_chart.update_layout(
        paper_bgcolor="#F5F7F9", plot_bgcolor="#F5F7F9",
        font=dict(color="#34495E", size=13),
        margin=dict(l=35, r=20, t=20, b=35), height=350,
    )
    forecast_chart.update_xaxes(dtick=1, showgrid=False)
    forecast_chart.update_yaxes(gridcolor="#E8EEF3", rangemode="tozero")
    st.plotly_chart(forecast_chart, width="stretch")
    st.dataframe(
        forward[forward.city == forecast_city][
            ["week", "forecast_orders", "low_sensitivity", "high_sensitivity"]
        ],
        column_config={
            "week": "Week",
            "forecast_orders": "Forecast orders",
            "low_sensitivity": "Low sensitivity",
            "high_sensitivity": "High sensitivity",
        },
        hide_index=True, width="stretch",
    )
    st.caption(
        "The range is forecast ± two times the city's backtest mean absolute error. "
        "It is a sensitivity range, not a confidence interval."
    )
with ask_tab:
    st.subheader("Ask the data")
    st.caption("Ask about any of the 12 official business questions. Answers show the verified result and SQL.")
    if "ask_messages" not in st.session_state:
        st.session_state.ask_messages = []
    if "ask_previous" not in st.session_state:
        st.session_state.ask_previous = None
    for role, content in st.session_state.ask_messages:
        with st.chat_message(role):
            st.markdown(content)
    prompt = st.chat_input("For example, what is the night repeat rate?")
    if prompt:
        with st.chat_message("user"):
            st.markdown(prompt)
        response, previous = respond(prompt, load_answers(), st.session_state.ask_previous)
        with st.chat_message("assistant"):
            st.markdown(response)
        st.session_state.ask_messages.extend([("user", prompt), ("assistant", response)])
        st.session_state.ask_previous = previous
st.subheader("Analysis and methodology")
st.download_button(
    "Download the full report (PDF)",
    data=(ROOT / "report/Zippto_Night_Owl_Report.pdf").read_bytes(),
    file_name="Zippto_Night_Owl_Report.pdf",
    mime="application/pdf",
)
for label,path in [
    ("Business questions and SQL","report/answers.md"),
    ("Data quality and cleaning","docs/cleaning_audit.md"),
    ("Unit economics by city and hour","report/unit_economics.md"),
    ("Free-delivery experiment","report/experiment.md"),
    ("Store schedule analysis","report/schedule.md"),
    ("Daytime ordering","report/daytime.md"),
    ("Demand forecast","report/forecast.md"),
    ("CFO recommendation","report/cfo_memo.md"),
    ("AI use and verification","docs/ai_usage.md"),
    ("20-minute walkthrough guide","docs/walkthrough.md"),
]:
    with st.expander(label):
        st.markdown((ROOT/path).read_text(encoding="utf-8"))
