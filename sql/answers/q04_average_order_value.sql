-- 4. What is the **average order value** (GMV) of night orders and of day orders since launch?
SELECT hour_band,round(avg(gmv_inr),2) AS aov_inr FROM clean_orders WHERE placed_ist>=TIMESTAMP '2026-09-28' GROUP BY hour_band ORDER BY hour_band;
