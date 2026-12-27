"""Reconcile contribution and report the city-by-hour-band cost build-up."""
from pathlib import Path

import duckdb
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
con = duckdb.connect(str(ROOT / "data/work/night_owl.duckdb"), read_only=True)
frame = con.execute(
    "SELECT * FROM city_hour_economics ORDER BY city, band_order"
).df()
city_fixed = con.execute(
    "SELECT city, sum(fixed_cost_inr) FROM store_nights GROUP BY city ORDER BY city"
).fetchall()
assert len(frame) == 24
assert np.isclose(frame.store_cost_inr.sum(), 2060800.0)
assert np.isclose(
    frame.contribution_inr.sum(),
    con.execute("""
        SELECT sum(variable_contribution_inr)
        FROM order_economics WHERE placed_ist>=TIMESTAMP '2026-09-28'
    """).fetchone()[0] - 2060800.0,
)
night_count = con.execute("""
    SELECT count(*) FROM clean_orders
    WHERE placed_ist>=TIMESTAMP '2026-09-28' AND hour_band='night'
""").fetchone()[0]
assert frame.loc[frame.band_order == 0, "orders"].sum() == night_count
con.close()
frame.to_parquet(ROOT / "data/dashboard/city_hour_economics.parquet", index=False)

lines = [
    "# Unit economics by city and order hour",
    "",
    "Since launch, delivered orders only. The 00–03 band is night. Net revenue is "
    "22% × (GMV − discount − refund) + delivery fee. Contribution subtracts the "
    "hourly rider cost, ₹7 packaging and every enabled store-night's ₹2,300 cost.",
    "Each city's full night store cost is assigned to its 00–03 band, including "
    "costs on nights with no orders. It is never charged to daytime bands.",
    "",
    "| City | IST hours | Orders | Net revenue/order | Rider/order | Packaging/order "
    "| Store cost/order | Contribution/order |",
    "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
]
for row in frame.itertuples(index=False):
    lines.append(
        f"| {row.city} | {row.hour_band} | {row.orders:,} | "
        f"₹{row.net_revenue_inr / row.orders:,.2f} | "
        f"₹{row.rider_cost_inr / row.orders:,.2f} | "
        f"₹{row.packaging_cost_inr / row.orders:,.2f} | "
        f"₹{row.store_cost_inr / row.orders:,.2f} | "
        f"₹{row.contribution_inr / row.orders:,.2f} |"
    )
lines.extend([
    "",
    f"The 16 enabled stores incurred ₹{frame.store_cost_inr.sum():,.0f} across "
    "896 store-nights. The 24 city-hour-band rows reconcile to total contribution. "
    f"The night band contains {night_count:,} delivered orders. "
    "Detailed calculation is in `sql/04_city_hour_economics.sql`.",
])
(ROOT / "report/unit_economics.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("City-hour economics reconciled across 24 rows.")
