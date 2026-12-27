CREATE OR REPLACE TABLE raw_orders AS
SELECT row_number() OVER () AS raw_row, *
FROM read_csv_auto('orders.csv', all_varchar=true);
CREATE OR REPLACE TABLE raw_customers AS SELECT * FROM read_csv_auto('customers.csv', all_varchar=true);
CREATE OR REPLACE TABLE raw_stores AS SELECT * FROM read_csv_auto('stores.csv', all_varchar=true);
CREATE OR REPLACE TABLE raw_assignment AS SELECT * FROM read_csv_auto('experiment_assignment.csv', all_varchar=true);
CREATE OR REPLACE TABLE rider_cost AS SELECT * FROM read_csv_auto('cost_rider_by_hour.csv');
CREATE OR REPLACE TABLE cost_config AS SELECT * FROM read_json_auto('cost_sheet.json');
CREATE OR REPLACE TABLE audit_counts AS
SELECT count(*) AS raw_rows,
       count(*) FILTER (WHERE status='DELIVERED') AS delivered_rows,
       count(*) FILTER (WHERE status='REFUNDED') AS refund_rows,
       count(*) FILTER (WHERE status='CANCELLED') AS cancelled_rows,
       count(*) FILTER (WHERE is_test='True') AS test_rows,
       count(*) FILTER (WHERE source_system='legacy_pos') AS utc_rows
FROM raw_orders;
