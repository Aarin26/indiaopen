"""Choose store-weekday opening rules using weeks 1–4, then replay weeks 5–8."""
from pathlib import Path
import duckdb
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
con = duckdb.connect(str(ROOT / "data/work/night_owl.duckdb"), read_only=True)
frame = con.execute("SELECT * FROM night_summary").df()
frame["night_date"] = pd.to_datetime(frame.night_date)
frame["week"] = (frame.night_date-pd.Timestamp("2026-09-28")).dt.days//7+1
frame["weekday"] = frame.night_date.dt.day_name()
train = frame[frame.week<=4]
test = frame[frame.week>4]
rule = train.groupby(["store_id","weekday"],as_index=False).agg(
    orders=("orders","sum"), contribution=("contribution_inr","sum"))
rule["open"] = rule.contribution>=0
retained = rule.loc[rule.open,"orders"].sum()/rule.orders.sum()
if retained < .90:
    candidates = rule[~rule.open].copy()
    candidates["loss_per_order"] = -candidates.contribution/candidates.orders.replace(0,float("inf"))
    for index in candidates.sort_values("loss_per_order").index:
        rule.loc[index,"open"] = True
        retained = rule.loc[rule.open,"orders"].sum()/rule.orders.sum()
        if retained>=.90:
            break
evaluation = test.merge(rule[["store_id","weekday","open"]],on=["store_id","weekday"])
lines = ["# Store schedule replay", "",
         "Rule selected from launch weeks 1–4 using each store and weekday's total contribution.",
         "Unprofitable combinations reopen in order of smallest loss per order until 90% of training orders are retained.",
         "The frozen rule is applied to weeks 5–8. Closed nights save fixed costs and lose their observed orders. Customer switching is unobserved.", "",
         "| Period | Open nights | Retained orders | Baseline contribution | Simulated contribution | Difference |",
         "| --- | ---: | ---: | ---: | ---: | ---: |"]
for label,data in [("Training",train.merge(rule[["store_id","weekday","open"]],on=["store_id","weekday"])),("Holdout",evaluation)]:
    kept=data[data.open]
    lines.append(f"| {label} | {len(kept)}/{len(data)} | {kept.orders.sum()/data.orders.sum():.1%} | ₹{data.contribution_inr.sum():,.0f} | ₹{kept.contribution_inr.sum():,.0f} | ₹{kept.contribution_inr.sum()-data.contribution_inr.sum():,.0f} |")
lines.extend(["", "This replay evaluates historical volume and costs under the closure assumption. It does not estimate displaced demand or the causal effect of closing stores."])
(ROOT/"report/schedule.md").write_text("\n".join(lines),encoding="utf-8")
print("Wrote report/schedule.md")
