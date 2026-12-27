"""Final local consistency checks for the answer key and dashboard extracts."""
from pathlib import Path
import json
import math

import duckdb
import pandas as pd
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
con = duckdb.connect(str(ROOT / "data/work/night_owl.duckdb"), read_only=True)
answers = json.loads((ROOT / "data/dashboard/answers.json").read_text(encoding="utf-8"))
assert len(answers) == 12
for answer in answers:
    actual = con.execute(answer["sql"]).fetchall()
    expected = [tuple(row) for row in answer["rows"]]
    assert actual == expected, f"Answer drift: question {answer['number']}"

orders = pd.read_parquet(ROOT / "data/dashboard/orders.parquet")
nights = pd.read_parquet(ROOT / "data/dashboard/nights.parquet")
city_hour = pd.read_parquet(ROOT / "data/dashboard/city_hour_economics.parquet")
post_launch = con.execute("""
    SELECT count(*), sum(gmv_inr), sum(variable_contribution_inr)
    FROM order_economics WHERE placed_ist>=TIMESTAMP '2026-09-28'
""").fetchone()
assert len(orders) == post_launch[0]
assert math.isclose(orders.gmv_inr.sum(), post_launch[1], abs_tol=0.01)
assert math.isclose(
    orders.variable_contribution_inr.sum(), post_launch[2], abs_tol=0.01
)
assert len(nights) == 896
assert math.isclose(nights.fixed_cost_inr.sum(), 2060800, abs_tol=0.01)
assert city_hour.orders.sum() == len(orders)
assert math.isclose(
    city_hour.contribution_inr.sum(),
    orders.variable_contribution_inr.sum() - nights.fixed_cost_inr.sum(),
    abs_tol=0.01,
)
assert len(pd.read_parquet(ROOT / "data/dashboard/experiment_weekly.parquet")) == 16
con.close()

report = pymupdf.open(str(ROOT / "report/Zippto_Night_Owl_Report.pdf"))
first_page = report[0].get_text()
assert "CFO decision memo" in first_page
assert "Data quality and cleaning" not in first_page
whole_report = "\n".join(page.get_text() for page in report)
for item in answers:
    assert item["sql_file"] in whole_report
assert "Free-delivery experiment" in whole_report
assert "Unit economics by city and hour band" in whole_report
print(
    f"Verified {len(answers)} SQL answers, {len(orders):,} dashboard rows, "
    f"{len(nights)} store-nights and {len(report)} report pages."
)
