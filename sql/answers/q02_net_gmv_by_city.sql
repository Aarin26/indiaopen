-- 2. What is the **net GMV** (GMV minus refunds) by city since launch? Rank the cities.
SELECT city, round(sum(gmv_inr-refund_inr),2) AS net_gmv_inr FROM clean_orders WHERE placed_ist>=TIMESTAMP '2026-09-28' GROUP BY city ORDER BY net_gmv_inr DESC;
