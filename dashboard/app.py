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
      .stApp {background: #F7F9FC; color: #14243A;}
      .block-container {max-width: 1500px; padding-top: 2.5rem; padding-bottom: 4rem;}
      [data-testid="stSidebar"] {background: #EAF0F5; border-right: 1px solid #D7E1E9;}
      [data-testid="stSidebar"] .stMarkdown p {color: #40556C;}
      h1, h2, h3 {color: #14243A; letter-spacing: -0.025em;}
      h1 {font-weight: 750; margin-bottom: .15rem;}
      [data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #DCE5EC;
        border-radius: 12px;
        padding: 1rem 1.1rem;
        box-shadow: 0 2px 8px rgba(20,36,58,.035);
      }
      [data-testid="stMetricLabel"] {color: #50657C; font-size: .89rem;}
      [data-testid="stMetricValue"] {color: #14243A; font-weight: 700;}
      [data-testid="stExpander"] {
        background: #FFFFFF;
        border: 1px solid #DCE5EC;
        border-radius: 10px;
      }
      div.stButton > button[kind="primary"] {background: #0F766E;}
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
cities = st.sidebar.multiselect("City", sorted(orders.city.unique()), default=sorted(orders.city.unique()))
bands = st.sidebar.multiselect("Order period", ["day", "night"], default=["day", "night"])
groups = st.sidebar.multiselect("Delivery fee experiment", sorted(orders.experiment_group.dropna().unique()), default=sorted(orders.experiment_group.dropna().unique()))
weeks = sorted(((pd.to_datetime(orders.order_date)-pd.Timestamp("2026-09-28")).dt.days//7+1).unique())
selected_weeks = st.sidebar.multiselect("Week since launch", weeks, default=weeks)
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
cards = st.columns(6)
for card,label,value in zip(cards,["Delivered orders","Gross merchandise value","Average order value","Contribution per order","Repeat customer rate","On-time delivery"],[f"{count:,}",f"₹{view.gmv_inr.sum():,.0f}",f"₹{view.gmv_inr.mean():,.0f}",f"₹{margin:,.2f}",f"{repeat:.1f}%",f"{view.on_time.mean()*100:.1f}%"]):
    card.metric(label,value)
if fixed == 0 and "night" in bands:
    st.caption("Contribution shown before shared night store costs for a selected experiment group.")
else:
    st.caption("Contribution includes the full fixed cost of selected store nights when both assignment groups are selected.")
summary = view.groupby(["week","city","hour_band"],as_index=False).agg(orders=("gmv_inr","size"),gmv=("gmv_inr","sum"),variable_contribution=("variable_contribution_inr","sum"))
st.subheader("Order volume by week")
chart = px.line(
    summary, x="week", y="orders", color="city", facet_row="hour_band", markers=True,
    labels={"week": "Week since launch", "orders": "Delivered orders", "city": "City", "hour_band": "Order period"},
    color_discrete_map={"Bengaluru": "#0F766E", "Mumbai": "#315A9A", "Gurugram": "#C17737", "Hyderabad": "#7A5DA8"},
)
chart.update_layout(
    paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF", font_color="#40556C",
    margin=dict(l=35, r=25, t=35, b=35), legend_title_text="City",
)
chart.update_xaxes(showgrid=False, dtick=1, linecolor="#DCE5EC")
chart.update_yaxes(gridcolor="#E8EEF3", zeroline=False)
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
