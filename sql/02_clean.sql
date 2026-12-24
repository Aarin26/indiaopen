CREATE OR REPLACE TABLE normalized AS
SELECT *,
       CASE
         WHEN lower(trim(city)) IN ('bengaluru','bangalore','blr') THEN 'Bengaluru'
         WHEN lower(trim(city)) IN ('mumbai','bombay') THEN 'Mumbai'
         WHEN lower(trim(city)) IN ('gurugram','gurgaon') THEN 'Gurugram'
         WHEN lower(trim(city)) IN ('hyderabad','hyd') THEN 'Hyderabad'
       END AS city_clean,
       CASE WHEN source_system='legacy_pos'
            THEN CAST(replace(replace(created_at,'T',' '),'Z','') AS TIMESTAMP) + INTERVAL 330 MINUTE
            ELSE CAST(created_at AS TIMESTAMP) END AS placed_ist,
       CAST(gmv AS DOUBLE) AS gmv_inr,
       CAST(discount AS DOUBLE) AS discount_inr,
       CAST(delivery_fee AS DOUBLE) AS delivery_fee_inr,
       TRY_CAST(promised_minutes AS DOUBLE) AS promised_mins,
       TRY_CAST(delivered_minutes AS DOUBLE) AS delivered_mins
FROM raw_orders;

CREATE OR REPLACE TABLE unique_events AS
SELECT * EXCLUDE (rn)
FROM (
  SELECT *,
         row_number() OVER (
           PARTITION BY order_id, status
           ORDER BY CASE WHEN source_system='app' THEN 0 ELSE 1 END, raw_row
         ) AS rn
  FROM normalized
)
WHERE rn=1;

CREATE OR REPLACE TABLE clean_refunds AS
SELECT regexp_replace(order_id, '-R$', '') AS delivered_order_id,
       -gmv_inr AS refund_inr
FROM unique_events
WHERE status='REFUNDED' AND is_test='False';

CREATE OR REPLACE TABLE clean_orders AS
SELECT d.order_id, d.customer_id, d.store_id, d.rider_id,
       s.city AS city, d.placed_ist, CAST(d.placed_ist AS DATE) AS order_date,
       hour(d.placed_ist) AS order_hour,
       CASE WHEN hour(d.placed_ist) < 4 THEN 'night' ELSE 'day' END AS hour_band,
       d.gmv_inr, d.discount_inr, d.delivery_fee_inr,
       coalesce(r.refund_inr,0) AS refund_inr,
       d.promised_mins, d.delivered_mins,
       a.experiment_group,
       CAST(s.night_enabled AS BOOLEAN) AS night_enabled
FROM unique_events d
JOIN raw_stores s ON d.store_id=s.store_id
LEFT JOIN clean_refunds r ON d.order_id=r.delivered_order_id
LEFT JOIN raw_assignment a ON d.customer_id=a.customer_id
WHERE d.status='DELIVERED' AND d.is_test='False';
