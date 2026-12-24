-- 5. What is the **on-time %** (delivered within the promised minutes) for night and for day orders since launch?
SELECT hour_band,round(100.0*count(*) FILTER (WHERE delivered_mins<=promised_mins)/count(*),2) AS on_time_pct FROM clean_orders WHERE placed_ist>=TIMESTAMP '2026-09-28' GROUP BY hour_band ORDER BY hour_band;
