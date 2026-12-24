-- 10. How many **duplicate order rows** did you remove?
SELECT count(*)-(SELECT count(*) FROM unique_events) AS duplicate_rows_removed FROM raw_orders;
