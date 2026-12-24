-- 11. How many **raw rows** have timestamps stamped in UTC?
SELECT count(*) AS raw_utc_rows FROM raw_orders WHERE source_system='legacy_pos';
