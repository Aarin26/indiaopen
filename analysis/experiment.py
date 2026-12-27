"""Customer-level randomized free-delivery analysis with balance and time checks."""
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
DATABASE = ROOT / "data/work/night_owl.duckdb"
LAUNCH = pd.Timestamp("2026-09-28")


def difference(control: np.ndarray, treated: np.ndarray) -> dict:
    c, t = np.asarray(control, dtype=float), np.asarray(treated, dtype=float)
    delta = t.mean() - c.mean()
    variance_c, variance_t = c.var(ddof=1), t.var(ddof=1)
    standard_error = np.sqrt(variance_c / len(c) + variance_t / len(t))
    df = (variance_c / len(c) + variance_t / len(t)) ** 2 / (
        (variance_c / len(c)) ** 2 / (len(c) - 1)
        + (variance_t / len(t)) ** 2 / (len(t) - 1)
    )
    critical = stats.t.ppf(0.975, df)
    return {
        "control": c.mean(), "treated": t.mean(), "difference": delta,
        "low": delta - critical * standard_error,
        "high": delta + critical * standard_error,
        "p": stats.ttest_ind(t, c, equal_var=False).pvalue,
    }


def aov_bootstrap(frame: pd.DataFrame, repetitions: int = 1200) -> dict:
    rng = np.random.default_rng(20261227)
    groups = {}
    for name in ("control", "free_delivery"):
        subset = frame[frame.experiment_group == name]
        groups[name] = (
            subset.night_gmv.to_numpy(float),
            subset.night_orders.to_numpy(float),
        )
    control_gmv, control_orders = groups["control"]
    free_gmv, free_orders = groups["free_delivery"]
    observed = free_gmv.sum() / free_orders.sum() - control_gmv.sum() / control_orders.sum()
    draws = np.empty(repetitions)
    for index in range(repetitions):
        c = rng.integers(0, len(control_gmv), len(control_gmv))
        t = rng.integers(0, len(free_gmv), len(free_gmv))
        draws[index] = (
            free_gmv[t].sum() / free_orders[t].sum()
            - control_gmv[c].sum() / control_orders[c].sum()
        )
    return {
        "control": control_gmv.sum() / control_orders.sum(),
        "treated": free_gmv.sum() / free_orders.sum(),
        "difference": observed,
        "low": np.quantile(draws, 0.025),
        "high": np.quantile(draws, 0.975),
        "p": 2 * min((draws >= 0).mean(), (draws <= 0).mean()),
    }


def main() -> None:
    con = duckdb.connect(str(DATABASE), read_only=True)
    assignments = con.execute("""
        SELECT a.customer_id, a.experiment_group, c.city
        FROM raw_assignment a JOIN raw_customers c USING(customer_id)
    """).df()
    if len(assignments) != assignments.customer_id.nunique():
        raise AssertionError("Experiment assignment must be unique per customer.")
    events = con.execute("""
        SELECT customer_id, placed_ist, hour_band, gmv_inr, delivery_fee_inr,
          variable_contribution_inr, experiment_group
        FROM order_economics
    """).df()
    events["placed_ist"] = pd.to_datetime(events.placed_ist)
    events["post"] = events.placed_ist >= LAUNCH
    events["night_post"] = events.post & events.hour_band.eq("night")
    events["pre"] = ~events.post
    events["week"] = ((events.placed_ist - LAUNCH).dt.days // 7 + 1).astype(int)
    night = events[events.night_post].copy()
    pre = events[events.pre].groupby("customer_id").size().rename("pre_orders")
    night_user = night.groupby("customer_id").agg(
        night_orders=("gmv_inr", "size"),
        night_gmv=("gmv_inr", "sum"),
        night_variable_margin=("variable_contribution_inr", "sum"),
    )
    frame = assignments.join(pre, on="customer_id").join(night_user, on="customer_id")
    for column in ("pre_orders", "night_orders", "night_gmv", "night_variable_margin"):
        frame[column] = frame[column].fillna(0)
    frame["night_buyer"] = frame.night_orders.gt(0).astype(int)
    control = frame[frame.experiment_group == "control"]
    treated = frame[frame.experiment_group == "free_delivery"]

    metrics = {
        "Night-buyer conversion": difference(control.night_buyer, treated.night_buyer),
        "Night orders per assigned user": difference(control.night_orders, treated.night_orders),
        "Night GMV per assigned user": difference(control.night_gmv, treated.night_gmv),
        "Night variable contribution per assigned user": difference(
            control.night_variable_margin, treated.night_variable_margin),
        "Night AOV, GMV per delivered order": aov_bootstrap(frame),
    }
    pre_balance = difference(control.pre_orders, treated.pre_orders)
    city_counts = pd.crosstab(assignments.city, assignments.experiment_group)
    city_counts["Free share"] = city_counts.free_delivery / city_counts.sum(axis=1)
    fee = night.groupby("experiment_group").agg(
        orders=("delivery_fee_inr", "size"),
        zero_fee=("delivery_fee_inr", lambda x: x.eq(0).sum()),
        mean_fee=("delivery_fee_inr", "mean"),
    )
    fee["zero_fee_share"] = fee.zero_fee / fee.orders

    weekly = (
        night.groupby(["experiment_group", "week"]).size()
        .rename("orders").reset_index()
        .merge(frame.groupby("experiment_group").size().rename("assigned_users").reset_index(),
               on="experiment_group")
    )
    weekly["orders_per_assigned_user"] = weekly.orders / weekly.assigned_users
    pivot = weekly.pivot(index="week", columns="experiment_group",
                         values="orders_per_assigned_user")
    pivot["lift_pct"] = 100 * (pivot.free_delivery / pivot.control - 1)
    weekly.to_parquet(ROOT / "data/dashboard/experiment_weekly.parquet", index=False)

    night["half"] = np.where(night.week <= 4, "early", "late")
    half_counts = night.groupby(["customer_id", "half"]).size().unstack(fill_value=0)
    half_frame = frame[["customer_id", "experiment_group"]].join(
        half_counts, on="customer_id").fillna(0)
    half_frame["change"] = half_frame.late - half_frame.early
    early = difference(half_frame.loc[half_frame.experiment_group == "control", "early"],
                       half_frame.loc[half_frame.experiment_group == "free_delivery", "early"])
    late = difference(half_frame.loc[half_frame.experiment_group == "control", "late"],
                      half_frame.loc[half_frame.experiment_group == "free_delivery", "late"])
    novelty = difference(half_frame.loc[half_frame.experiment_group == "control", "change"],
                         half_frame.loc[half_frame.experiment_group == "free_delivery", "change"])
    con.close()

    lines = [
        "# Free-delivery experiment", "",
        "Unit of analysis is the assigned customer. Zero-order customers are included. "
        "The intervention is night delivery fee assignment. Both groups could order at night.",
        "",
        f"**Assignment:** {len(control):,} control and {len(treated):,} free-delivery users. "
        "Every assigned customer appears once.",
        f"**Pre-launch balance:** orders per assigned user were {pre_balance['control']:.3f} "
        f"in control and {pre_balance['treated']:.3f} in free delivery. "
        f"Difference {pre_balance['difference']:+.3f}, 95% CI "
        f"[{pre_balance['low']:+.3f}, {pre_balance['high']:+.3f}].",
        "",
        "### City balance", "",
        "| City | Control | Free delivery | Free-delivery share |",
        "| --- | ---: | ---: | ---: |",
    ]
    for city, row in city_counts.iterrows():
        lines.append(f"| {city} | {int(row['control']):,} | "
                     f"{int(row['free_delivery']):,} | {row['Free share']:.1%} |")
    lines.extend([
        "",
        "### Treatment check", "",
        "| Assigned group | Night orders | Zero-fee share | Mean night fee |",
        "| --- | ---: | ---: | ---: |",
    ])
    for group, row in fee.iterrows():
        lines.append(f"| {group} | {int(row['orders']):,} | "
                     f"{row['zero_fee_share']:.1%} | ₹{row['mean_fee']:.2f} |")
    lines.extend([
        "",
        "### Outcomes", "",
        "| Metric | Control | Free delivery | Difference | 95% CI | p-value |",
        "| --- | ---: | ---: | ---: | --- | ---: |",
    ])
    for label, result in metrics.items():
        lines.append(
            f"| {label} | {result['control']:.4f} | {result['treated']:.4f} | "
            f"{result['difference']:+.4f} | "
            f"[{result['low']:+.4f}, {result['high']:+.4f}] | "
            f"{result['p']:.4g} |"
        )
    lines.extend([
        "",
        "Mean-difference intervals and p-values use Welch's customer-level test. "
        "AOV is total night GMV divided by night delivered orders. Its interval and "
        "two-sided p-value use 1,200 customer bootstrap resamples per group with seed 20261227.",
        "The contribution comparison uses variable contribution per assigned customer. "
        "Store-night fixed cost is shared across treatment groups because the stores "
        "were open for both. An equal cost per assigned customer would cancel in the "
        "group difference. The result does not estimate the effect of opening stores.",
        "",
        "### Weekly night order frequency", "",
        "| Launch week | Control orders/user | Free-delivery orders/user | Lift |",
        "| --- | ---: | ---: | ---: |",
    ])
    for week, row in pivot.iterrows():
        lines.append(f"| {int(week)} | {row['control']:.4f} | "
                     f"{row['free_delivery']:.4f} | {row['lift_pct']:+.1f}% |")
    lines.extend([
        "",
        f"The free-delivery effect was {early['difference']:+.4f} orders per assigned user "
        f"in weeks 1–4 and {late['difference']:+.4f} in weeks 5–8. "
        f"The late-minus-early change in effect was {novelty['difference']:+.4f}, "
        f"95% CI [{novelty['low']:+.4f}, {novelty['high']:+.4f}]. "
        "This checks for a changing effect over the observed period. Weekly estimates "
        "are descriptive because each week has less data.",
    ])
    (ROOT / "report/experiment.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Experiment report written")
    print("Frequency", metrics["Night orders per assigned user"])
    print("AOV", metrics["Night AOV, GMV per delivered order"])
    print("Novelty", novelty)


if __name__ == "__main__":
    main()
