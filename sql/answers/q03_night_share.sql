-- 3. What **share of orders** since launch are night orders (%)?
SELECT round(100.0*count(*) FILTER (WHERE hour_band='night')/count(*),2) AS night_share_pct FROM clean_orders WHERE placed_ist>=TIMESTAMP '2026-09-28';
