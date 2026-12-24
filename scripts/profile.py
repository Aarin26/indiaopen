"""Inspect raw input shapes before choosing cleaning rules."""
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
con = duckdb.connect()
con.execute("CREATE TABLE orders AS SELECT * FROM read_csv_auto(?, all_varchar=true)", [str(ROOT / "orders.csv")])
queries = {
    "rows": "SELECT count(*) FROM orders",
    "status": "SELECT status, count(*) FROM orders GROUP BY 1 ORDER BY 2 DESC",
    "source": "SELECT source_system, count(*), sum(created_at LIKE '%Z') FROM orders GROUP BY 1",
    "test": "SELECT is_test, count(*) FROM orders GROUP BY 1",
    "city": "SELECT city, count(*) FROM orders GROUP BY 1 ORDER BY 2 DESC",
    "duplicate IDs": "SELECT count(*), count(DISTINCT order_id) FROM orders WHERE status='DELIVERED'",
    "duplicate rows": "SELECT count(*) FROM (SELECT *, count(*) OVER (PARTITION BY order_id,status,created_at,gmv) AS n FROM orders) WHERE n>1",
    "refunds": "SELECT min(try_cast(gmv AS DOUBLE)), max(try_cast(gmv AS DOUBLE)), count(*) FROM orders WHERE status='REFUNDED'",
    "dates": "SELECT min(created_at), max(created_at) FROM orders",
    "duplicate status IDs": "SELECT status,count(*),count(DISTINCT order_id) FROM orders GROUP BY 1",
    "refund match": "SELECT count(*),count(DISTINCT r.order_id) FROM orders r JOIN orders d ON regexp_replace(r.order_id,'-R$','')=d.order_id AND d.status='DELIVERED' WHERE r.status='REFUNDED'",
    "duplicate variants": "SELECT count(*) FROM (SELECT order_id,status,count(DISTINCT gmv) g,count(DISTINCT created_at) t FROM orders GROUP BY 1,2) WHERE g>1 OR t>1",
    "variant sample": "SELECT order_id,status,created_at,gmv,city,source_system FROM orders WHERE order_id IN (SELECT order_id FROM orders GROUP BY 1 HAVING count(DISTINCT created_at)>1) ORDER BY order_id LIMIT 12",
}
for name, sql in queries.items():
    print(name, con.execute(sql).fetchall())
