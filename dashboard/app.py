"""Interactive view of the verified Night Owl dataset."""
from pathlib import Path
import duckdb
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
st.set_page_config(page_title="Zippto Night Owl", layout="wide")
st.title("Zippto Night Owl")
st.caption("Delivered orders since 28 September 2026 · Times in IST · INR")
con = duckdb.connect()
orders = con.execute("""
  SELECT city,store_id,order_date,order_hour,hour_band,experiment_group,
    gmv_inr,refund_inr,variable_contribution_inr,customer_id,
    delivered_mins<=promised_mins AS on_time
  FROM read_parquet('data/dashboard/orders.parquet')
""").df()
stores = con.execute("SELECT city,store_id,night_date,fixed_cost_inr,orders,contribution_inr FROM read_parquet('data/dashboard/nights.parquet')").df()
con.close()
cities = st.sidebar.multiselect("City", sorted(orders.city.unique()), default=sorted(orders.city.unique()))
bands = st.sidebar.multiselect("Hour band", ["day", "night"], default=["day", "night"])
groups = st.sidebar.multiselect("Experiment group", sorted(orders.experiment_group.dropna().unique()), default=sorted(orders.experiment_group.dropna().unique()))
weeks = sorted(((pd.to_datetime(orders.order_date)-pd.Timestamp("2026-09-28")).dt.days//7+1).unique())
selected_weeks = st.sidebar.multiselect("Launch week", weeks, default=weeks)
orders["week"] = (pd.to_datetime(orders.order_date)-pd.Timestamp("2026-09-28")).dt.days//7+1
view = orders[orders.city.isin(cities) & orders.hour_band.isin(bands) & orders.experiment_group.isin(groups) & orders.week.isin(selected_weeks)]
if view.empty:
    st.info("No delivered orders match these filters.")
    st.stop()
count = len(view)
repeat = (view.groupby("customer_id").size().ge(2).mean()*100)
variable = view.variable_contribution_inr.sum()
selected_nights = stores[stores.city.isin(cities) & (((pd.to_datetime(stores.night_date)-pd.Timestamp("2026-09-28")).dt.days//7+1).isin(selected_weeks))]
fixed = selected_nights.fixed_cost_inr.sum() if "night" in bands and set(groups)==set(orders.experiment_group.dropna().unique()) else 0
margin = (variable-fixed)/count
cards = st.columns(6)
for card,label,value in zip(cards,["Orders","GMV","AOV","Contribution/order","Repeat customers","On time"],[f"{count:,}",f"₹{view.gmv_inr.sum():,.0f}",f"₹{view.gmv_inr.mean():,.0f}",f"₹{margin:,.2f}",f"{repeat:.1f}%",f"{view.on_time.mean()*100:.1f}%"]):
    card.metric(label,value)
if fixed == 0 and "night" in bands:
    st.caption("Contribution shown before shared night store costs for a selected experiment group.")
else:
    st.caption("Contribution includes the full fixed cost of selected store nights when both assignment groups are selected.")
summary = view.groupby(["week","city","hour_band"],as_index=False).agg(orders=("gmv_inr","size"),gmv=("gmv_inr","sum"),variable_contribution=("variable_contribution_inr","sum"))
st.plotly_chart(px.line(summary,x="week",y="orders",color="city",facet_row="hour_band",markers=True),use_container_width=True)
st.subheader("Store drill-down")
store = st.selectbox("Store", sorted(view.store_id.unique()))
st.dataframe(selected_nights[selected_nights.store_id==store][["night_date","orders","contribution_inr"]],use_container_width=True)
st.subheader("Evidence")
for label,path in [
    ("12 answers and SQL","report/answers.md"),
    ("Cleaning audit","docs/cleaning_audit.md"),
    ("Experiment","report/experiment.md"),
    ("Schedule replay","report/schedule.md"),
    ("CFO memo","report/cfo_memo.md"),
]:
    with st.expander(label):
        st.markdown((ROOT/path).read_text(encoding="utf-8"))
