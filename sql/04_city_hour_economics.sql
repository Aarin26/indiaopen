CREATE OR REPLACE TABLE city_hour_economics AS
WITH classified AS (
  SELECT city,
    CASE
      WHEN order_hour BETWEEN 0 AND 3 THEN '00–03 night'
      WHEN order_hour BETWEEN 4 AND 7 THEN '04–07'
      WHEN order_hour BETWEEN 8 AND 11 THEN '08–11'
      WHEN order_hour BETWEEN 12 AND 17 THEN '12–17'
      WHEN order_hour BETWEEN 18 AND 21 THEN '18–21'
      ELSE '22–23'
    END AS hour_band,
    CASE WHEN order_hour < 4 THEN 0
      WHEN order_hour < 8 THEN 1
      WHEN order_hour < 12 THEN 2
      WHEN order_hour < 18 THEN 3
      WHEN order_hour < 22 THEN 4
      ELSE 5 END AS band_order,
    gmv_inr, discount_inr, refund_inr, net_revenue_inr,
    rider_cost_inr, packaging_cost_inr, variable_contribution_inr
  FROM order_economics
  WHERE placed_ist >= TIMESTAMP '2026-09-28'
),
orders AS (
  SELECT city, hour_band, band_order,
    count(*) AS orders,
    sum(gmv_inr) AS gmv_inr,
    sum(discount_inr) AS discount_inr,
    sum(refund_inr) AS refund_inr,
    sum(net_revenue_inr) AS net_revenue_inr,
    sum(rider_cost_inr) AS rider_cost_inr,
    sum(packaging_cost_inr) AS packaging_cost_inr,
    sum(variable_contribution_inr) AS variable_contribution_inr
  FROM classified
  GROUP BY city, hour_band, band_order
),
fixed AS (
  SELECT city, sum(fixed_cost_inr) AS night_store_cost_inr
  FROM store_nights GROUP BY city
)
SELECT o.*, CASE WHEN o.band_order=0 THEN f.night_store_cost_inr ELSE 0 END
  AS store_cost_inr,
  o.variable_contribution_inr
    - CASE WHEN o.band_order=0 THEN f.night_store_cost_inr ELSE 0 END
    AS contribution_inr
FROM orders o JOIN fixed f USING(city);
