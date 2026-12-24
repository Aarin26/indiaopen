"""Optimize store-weekday opening rules and replay them on later nights."""
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from scipy.optimize import Bounds, LinearConstraint, milp

ROOT = Path(__file__).resolve().parents[1]
LAUNCH = pd.Timestamp("2026-09-28")
WEEKDAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def prepare_nights(frame: pd.DataFrame) -> pd.DataFrame:
    nights = frame.copy()
    nights["night_date"] = pd.to_datetime(nights["night_date"])
    nights["week"] = ((nights["night_date"] - LAUNCH).dt.days // 7 + 1).astype(int)
    nights["weekday"] = nights["night_date"].dt.day_name()
    return nights


def optimize_schedule(nights: pd.DataFrame, retention: float = 0.90) -> pd.DataFrame:
    """Maximize training contribution with a minimum share of observed orders."""
    train = nights[nights["week"] <= 4]
    rules = train.groupby(["store_id", "weekday"], as_index=False).agg(
        orders=("orders", "sum"),
        contribution_inr=("contribution_inr", "sum"),
    )
    required_orders = int(np.ceil(retention * rules["orders"].sum() - 1e-10))
    constraint = LinearConstraint(
        rules["orders"].to_numpy(dtype=float)[None, :],
        lb=[required_orders],
        ub=[np.inf],
    )
    result = milp(
        c=-rules["contribution_inr"].to_numpy(dtype=float),
        integrality=np.ones(len(rules)),
        bounds=Bounds(np.zeros(len(rules)), np.ones(len(rules))),
        constraints=constraint,
        options={"time_limit": 30, "mip_rel_gap": 0.001},
    )
    if result.x is None:
        raise RuntimeError(f"Schedule optimization failed: {result.message}")
    rules["open"] = result.x > 0.5
    return rules


def replay(nights: pd.DataFrame, rules: pd.DataFrame, shift_share: float = 0.0,
           daytime_margin_per_order: float = 0.0) -> pd.DataFrame:
    """Evaluate a fixed weekly schedule under explicit demand-shift assumptions."""
    evaluated = nights.merge(
        rules[["store_id", "weekday", "open"]],
        on=["store_id", "weekday"],
        how="left",
        validate="many_to_one",
    )
    if evaluated["open"].isna().any():
        raise ValueError("The schedule needs one rule for every store and weekday.")
    evaluated["open"] = evaluated["open"].astype(bool)
    evaluated["simulated_contribution_inr"] = np.where(
        evaluated["open"],
        evaluated["contribution_inr"],
        evaluated["orders"] * shift_share * daytime_margin_per_order,
    )
    return evaluated


def summary(evaluated: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for label, subset in [("Training · weeks 1–4", evaluated[evaluated.week <= 4]),
                          ("Holdout · weeks 5–8", evaluated[evaluated.week > 4])]:
        kept = subset[subset.open]
        baseline = subset.contribution_inr.sum()
        scenario = subset.simulated_contribution_inr.sum()
        rows.append({
            "Period": label,
            "Open nights": f"{len(kept)}/{len(subset)}",
            "Orders retained": int(kept.orders.sum()),
            "Orders at risk": int(subset.orders.sum() - kept.orders.sum()),
            "Retained share": kept.orders.sum() / subset.orders.sum(),
            "Baseline contribution": baseline,
            "Scenario contribution": scenario,
            "Difference": scenario - baseline,
        })
    return pd.DataFrame(rows)


def main() -> None:
    con = duckdb.connect(str(ROOT / "data/work/night_owl.duckdb"), read_only=True)
    nights = prepare_nights(con.execute("SELECT * FROM night_summary").df())
    day_margin = con.execute("""
        SELECT sum(variable_contribution_inr)/count(*)
        FROM order_economics
        WHERE placed_ist >= TIMESTAMP '2026-09-28' AND hour_band='day'
    """).fetchone()[0]
    con.close()
    rules = optimize_schedule(nights)
    evaluated = replay(nights, rules)
    baseline_check = replay(nights, rules.assign(open=True))
    if not np.isclose(baseline_check.simulated_contribution_inr.sum(),
                      nights.contribution_inr.sum()):
        raise AssertionError("The all-open replay does not match historical contribution.")
    output = ROOT / "data/dashboard"
    nights.to_parquet(output / "schedule_nights.parquet", index=False)
    rules.to_parquet(output / "schedule_rules.parquet", index=False)
    results = summary(evaluated)
    lines = [
        "# Store schedule scenario",
        "",
        "The schedule maximizes observed contribution in launch weeks 1–4 while retaining "
        "at least 90% of those weeks' night orders. It then replays the fixed schedule "
        "on weeks 5–8. All 16 stores and seven weekdays are included.",
        "",
        "| Period | Open nights | Orders retained | Orders at risk | Retained share | "
        "Baseline contribution | Scenario contribution | Difference |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for row in results.to_dict("records"):
        lines.append(
            f"| {row['Period']} | {row['Open nights']} | {row['Orders retained']:,} | "
            f"{row['Orders at risk']:,} | {row['Retained share']:.1%} | "
            f"₹{row['Baseline contribution']:,.0f} | ₹{row['Scenario contribution']:,.0f} | "
            f"₹{row['Difference']:,.0f} |"
        )
    lines.extend([
        "",
        f"The observed post-launch daytime variable contribution averaged ₹{day_margin:,.2f} "
        "per delivered order. The dashboard uses this as an optional shift scenario.",
        "",
        "The baseline assumes closed nights save their fixed store cost and lose all "
        "orders placed on those nights. The shift slider credits a chosen share of "
        "those orders with the observed daytime variable margin. It does not measure "
        "customer switching, long-term retention, or the causal impact of closing a store.",
        "All-open replay exactly matches historical contribution. The full eight-week "
        "data was explored before the schedule was finalized, so the later-week replay "
        "is a time split and not a fully blind prospective test.",
    ])
    (ROOT / "report/schedule.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(results.to_string(index=False))


if __name__ == "__main__":
    main()
