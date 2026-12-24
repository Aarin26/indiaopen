"""Customer-level free-delivery experiment analysis."""
from pathlib import Path
import duckdb
import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
con = duckdb.connect(str(ROOT / "data/work/night_owl.duckdb"), read_only=True)
frame = con.execute("""
    WITH activity AS (
      SELECT customer_id,
        count(*) FILTER (WHERE placed_ist>=TIMESTAMP '2026-09-28' AND hour_band='night') AS night_orders,
        count(*) FILTER (WHERE placed_ist<TIMESTAMP '2026-09-28') AS pre_orders,
        sum(gmv_inr) FILTER (WHERE placed_ist>=TIMESTAMP '2026-09-28' AND hour_band='night') AS night_gmv,
        sum(variable_contribution_inr) FILTER (WHERE placed_ist>=TIMESTAMP '2026-09-28' AND hour_band='night') AS night_variable_margin
      FROM order_economics GROUP BY customer_id
    )
    SELECT a.customer_id,a.experiment_group,
      coalesce(b.night_orders,0) night_orders,coalesce(b.pre_orders,0) pre_orders,
      coalesce(b.night_gmv,0) night_gmv,
      coalesce(b.night_variable_margin,0) night_variable_margin
    FROM raw_assignment a LEFT JOIN activity b USING(customer_id)
""").df()
control = frame[frame.experiment_group == "control"]
treated = frame[frame.experiment_group == "free_delivery"]
lines = ["# Free-delivery experiment", "",
         "Unit of analysis is the assigned customer. Zero-order customers are included.",
         "Intervals below are 95% Welch intervals for differences between group means.",
         "Store fixed costs are shared across both groups and excluded from the customer-level margin contrast.", ""]
for label, values in {
    "Night-buyer conversion": (treated.night_orders.gt(0), control.night_orders.gt(0)),
    "Night orders per assigned user": (treated.night_orders, control.night_orders),
    "Pre-launch orders per assigned user": (treated.pre_orders, control.pre_orders),
    "Night GMV per assigned user": (treated.night_gmv, control.night_gmv),
    "Night variable contribution per assigned user": (treated.night_variable_margin, control.night_variable_margin),
}.items():
    t, c = (np.asarray(x, dtype=float) for x in values)
    difference = t.mean()-c.mean()
    se = np.sqrt(t.var(ddof=1)/len(t)+c.var(ddof=1)/len(c))
    ci = (difference-1.96*se, difference+1.96*se)
    p = stats.ttest_ind(t,c,equal_var=False).pvalue
    lines.append(f"| {label} | {c.mean():.4f} | {t.mean():.4f} | {difference:.4f} | [{ci[0]:.4f}, {ci[1]:.4f}] | {p:.4g} |")
lines.insert(5,"| Metric | Control | Free delivery | Difference | 95% CI | p-value |")
lines.insert(6,"| --- | ---: | ---: | ---: | --- | ---: |")
lines[7:8] = []
lines.extend(["", "Conversion is a customer-level indicator. GMV and variable contribution use delivered night orders.",
              "The pre-launch comparison is descriptive and checks one aspect of assignment balance."])
(ROOT / "report/experiment.md").write_text("\n".join(lines), encoding="utf-8")
print("\n".join(lines))
