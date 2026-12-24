-- 9. What is the **refund rate** (refunded GMV as % of GMV) for night and for day orders since launch?
SELECT hour_band,round(100.0*sum(refund_inr)/sum(gmv_inr),2) AS refund_pct FROM clean_orders WHERE placed_ist>=TIMESTAMP '2026-09-28' GROUP BY hour_band ORDER BY hour_band;
