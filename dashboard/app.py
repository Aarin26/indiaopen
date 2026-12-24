"""Interactive view of the verified Night Owl dataset."""
from pathlib import Path
import duckdb
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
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
  FROM read_parquet('data/dashboard/orders.parquet')
""").df()
stores = con.execute("SELECT city,store_id,night_date,fixed_cost_inr,orders,contribution_inr FROM read_parquet('data/dashboard/nights.parquet')").df()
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
st.subheader("Analysis and methodology")
for label,path in [
    ("Business questions and SQL","report/answers.md"),
    ("Data quality and cleaning","docs/cleaning_audit.md"),
    ("Free-delivery experiment","report/experiment.md"),
    ("Store schedule analysis","report/schedule.md"),
    ("CFO recommendation","report/cfo_memo.md"),
]:
    with st.expander(label):
        st.markdown((ROOT/path).read_text(encoding="utf-8"))
