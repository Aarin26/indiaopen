CREATE OR REPLACE TABLE store_nights AS
SELECT s.store_id, s.city, d.night_date,
       2300.0 AS fixed_cost_inr
FROM raw_stores s
CROSS JOIN generate_series(DATE '2026-09-28', DATE '2026-11-22', INTERVAL 1 DAY) AS d(night_date)
WHERE CAST(s.night_enabled AS BOOLEAN);

CREATE OR REPLACE TABLE order_economics AS
SELECT o.*,
       0.22 * (o.gmv_inr - o.discount_inr - o.refund_inr)
         + o.delivery_fee_inr AS net_revenue_inr,
       rc.rider_cost_per_order AS rider_cost_inr,
       7.0 AS packaging_cost_inr,
       0.22 * (o.gmv_inr - o.discount_inr - o.refund_inr)
         + o.delivery_fee_inr - rc.rider_cost_per_order - 7.0
         AS variable_contribution_inr
FROM clean_orders o
JOIN rider_cost rc ON o.order_hour=rc.hour;

CREATE OR REPLACE TABLE night_summary AS
SELECT sn.store_id, sn.city, sn.night_date, sn.fixed_cost_inr,
       count(e.order_id) AS orders,
       coalesce(sum(e.variable_contribution_inr),0) AS variable_contribution_inr,
       coalesce(sum(e.variable_contribution_inr),0)-sn.fixed_cost_inr
         AS contribution_inr
FROM store_nights sn
LEFT JOIN order_economics e
  ON e.store_id=sn.store_id AND e.order_date=sn.night_date
  AND e.hour_band='night'
GROUP BY sn.store_id, sn.city, sn.night_date, sn.fixed_cost_inr;
