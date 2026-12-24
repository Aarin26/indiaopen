"""Daytime ordering analysis and a backtested four-week night-demand forecast."""
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data/dashboard"
DB = ROOT / "data/work/night_owl.duckdb"


def mean_difference(frame: pd.DataFrame, column: str) -> tuple[float, float, float, float]:
    free = frame.loc[frame.experiment_group == "free_delivery", column].to_numpy(float)
    control = frame.loc[frame.experiment_group == "control", column].to_numpy(float)
    difference = free.mean() - control.mean()
    se = np.sqrt(free.var(ddof=1) / len(free) + control.var(ddof=1) / len(control))
    return control.mean(), free.mean(), difference, 1.96 * se


def daytime_analysis(con: duckdb.DuckDBPyConnection) -> tuple[str, pd.DataFrame]:
    customer = con.execute("""
        WITH counts AS (
          SELECT customer_id,
            count(*) FILTER (WHERE placed_ist < TIMESTAMP '2026-09-28'
              AND hour_band='day') AS pre_day,
            count(*) FILTER (WHERE placed_ist >= TIMESTAMP '2026-09-28'
              AND hour_band='day') AS post_day,
            count(*) FILTER (WHERE placed_ist >= TIMESTAMP '2026-09-28'
              AND hour_band='night') AS post_night,
            sum(variable_contribution_inr) FILTER (
              WHERE placed_ist >= TIMESTAMP '2026-09-28'
                AND hour_band='night') AS night_variable_margin
          FROM order_economics GROUP BY customer_id
        )
        SELECT a.customer_id, a.experiment_group,
          coalesce(c.pre_day,0) pre_day, coalesce(c.post_day,0) post_day,
          coalesce(c.post_night,0) post_night,
          coalesce(c.night_variable_margin,0) night_variable_margin
        FROM raw_assignment a LEFT JOIN counts c USING(customer_id)
    """).df()
    customer["night_buyer"] = customer.post_night > 0
    customer["day_change"] = customer.post_day - customer.pre_day
    customer.to_parquet(OUTPUT / "customer_behavior.parquet", index=False)

    cohort = customer.groupby("night_buyer", as_index=False).agg(
        assigned_users=("customer_id", "size"),
        pre_day_per_user=("pre_day", "mean"),
        post_day_per_user=("post_day", "mean"),
        change_per_user=("day_change", "mean"),
    )
    day_control, day_free, day_difference, day_width = mean_difference(customer, "post_day")
    conversion = customer.assign(converted=customer.night_buyer.astype(int))
    _, _, conversion_difference, conversion_width = mean_difference(conversion, "converted")
    _, _, margin_difference, margin_width = mean_difference(customer, "night_variable_margin")
    day_margin = con.execute("""
        SELECT avg(variable_contribution_inr) FROM order_economics
        WHERE placed_ist >= TIMESTAMP '2026-09-28' AND hour_band='day'
    """).fetchone()[0]
    required = -margin_difference / day_margin if margin_difference < 0 and day_margin > 0 else 0
    buyer_cost = -margin_difference / conversion_difference if margin_difference < 0 and conversion_difference > 0 else None

    lines = [
        "# Daytime ordering and the cost of growth", "",
        "All 42,000 assigned users, including zero-order users, are included in the "
        "randomized group comparison. Pre- and post-launch windows each span eight weeks.",
        "",
        "| Cohort based on post-launch night purchase | Assigned users | Pre-launch day orders/user | "
        "Post-launch day orders/user | Change/user |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for row in cohort.to_dict("records"):
        lines.append(
            f"| {'Night buyer' if row['night_buyer'] else 'Other assigned user'} | "
            f"{row['assigned_users']:,} | {row['pre_day_per_user']:.3f} | "
            f"{row['post_day_per_user']:.3f} | {row['change_per_user']:+.3f} |"
        )
    lines.extend([
        "",
        "The cohorts are defined using behavior after launch. Their difference is "
        "descriptive and can reflect selection and differing customer tenure.",
        "",
        f"Post-launch daytime orders per assigned user were {day_control:.3f} in control "
        f"and {day_free:.3f} in free delivery. The randomized difference was "
        f"{day_difference:+.3f} with a 95% Welch interval of "
        f"[{day_difference-day_width:+.3f}, {day_difference+day_width:+.3f}].",
        f"The night-buyer conversion difference was {conversion_difference:+.4f} "
        f"with an interval of [{conversion_difference-conversion_width:+.4f}, "
        f"{conversion_difference+conversion_width:+.4f}].",
        f"Night variable contribution per assigned user differed by ₹{margin_difference:+.2f} "
        f"with an interval of [₹{margin_difference-margin_width:+.2f}, "
        f"₹{margin_difference+margin_width:+.2f}].",
        "",
        f"Observed daytime variable contribution averaged ₹{day_margin:.2f} per order. "
        f"Offsetting the point-estimate night margin loss would require "
        f"{required:.3f} extra daytime orders per assigned user. The observed "
        f"daytime difference was {day_difference:+.3f}.",
    ])
    if buyer_cost is not None:
        lines.append(
            f"The point-estimate cost per additional night buyer is ₹{buyer_cost:,.0f}. "
            "Conversion's interval includes zero, so this ratio is unstable and "
            "should not be used as a precise acquisition cost."
        )
    lines.append(
        "The experiment estimates the effect of assignment to free delivery. "
        "Daytime orders are measured on the same assigned-user denominator. "
        "The eight-week windows do not equalize exposure for customers who signed up later."
    )
    return "\n".join(lines) + "\n", customer


def forecast(con: duckdb.DuckDBPyConnection) -> tuple[str, pd.DataFrame, pd.DataFrame]:
    weekly = con.execute("""
        SELECT city, floor(date_diff('day', DATE '2026-09-28',
          CAST(night_date AS DATE)) / 7) + 1 AS week, sum(orders) AS orders
        FROM night_summary
        GROUP BY city, week ORDER BY city, week
    """).df()
    backtests = []
    predictions = []
    for city, data in weekly.groupby("city"):
        history = data.sort_values("week").orders.to_numpy(float)
        for week in range(5, 9):
            actual = history[week - 1]
            backtests.extend([
                {"city": city, "week": week, "method": "Last week",
                 "forecast": history[week - 2], "actual": actual},
                {"city": city, "week": week, "method": "Four-week average",
                 "forecast": history[week - 5:week - 1].mean(), "actual": actual},
            ])
    backtest = pd.DataFrame(backtests)
    backtest["absolute_error"] = (backtest.forecast - backtest.actual).abs()
    errors = backtest.groupby("method").absolute_error.mean()
    method = errors.idxmin()
    for city, data in weekly.groupby("city"):
        history = list(data.sort_values("week").orders.to_numpy(float))
        city_error = backtest[(backtest.city == city) & (backtest.method == method)].absolute_error.mean()
        for week in range(9, 13):
            predicted = history[-1] if method == "Last week" else np.mean(history[-4:])
            predictions.append({
                "city": city, "week": week, "forecast_orders": round(predicted),
                "low_sensitivity": max(0, round(predicted - 2 * city_error)),
                "high_sensitivity": round(predicted + 2 * city_error),
                "method": method,
            })
            history.append(predicted)
    forward = pd.DataFrame(predictions)
    weekly.to_parquet(OUTPUT / "night_weekly_history.parquet", index=False)
    backtest.to_parquet(OUTPUT / "night_forecast_backtest.parquet", index=False)
    forward.to_parquet(OUTPUT / "night_forecast.parquet", index=False)
    lines = [
        "# Four-week night demand forecast", "",
        "Each city forecast uses delivered night orders, including zero-order store nights. "
        "Weeks 5–8 are evaluated one week at a time using only earlier observed weeks. "
        "The method with the lower overall mean absolute error is used for weeks 9–12.",
        "",
        "| Method | Mean absolute error, city-week orders |",
        "| --- | ---: |",
    ]
    for name, error in errors.items():
        lines.append(f"| {name} | {error:.1f} |")
    lines.extend(["", f"Selected method: **{method}**.", "",
                  "| City | Week | Forecast orders | Sensitivity range |",
                  "| --- | ---: | ---: | ---: |"])
    for row in forward.to_dict("records"):
        lines.append(
            f"| {row['city']} | {row['week']} | {row['forecast_orders']:,} | "
            f"{row['low_sensitivity']:,}–{row['high_sensitivity']:,} |"
        )
    lines.extend([
        "",
        "The range is forecast ± two times that city's backtest mean absolute error, "
        "clipped at zero. It is a sensitivity band, not a statistical confidence interval. "
        "Only eight post-launch weeks are available, and forecasts assume the current "
        "fee policy and store schedule remain in place.",
    ])
    return "\n".join(lines) + "\n", weekly, forward


def main() -> None:
    con = duckdb.connect(str(DB), read_only=True)
    daytime_report, customer = daytime_analysis(con)
    forecast_report, history, forward = forecast(con)
    con.close()
    (ROOT / "report/daytime.md").write_text(daytime_report, encoding="utf-8")
    (ROOT / "report/forecast.md").write_text(forecast_report, encoding="utf-8")
    print("Wrote daytime and forecast reports")
    print("Assigned users", len(customer))
    print(forward.groupby("city").forecast_orders.sum().to_string())


if __name__ == "__main__":
    main()
