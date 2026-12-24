# SQL execution order

Run `01_quality.sql` against raw inputs, then `02_clean.sql` and `03_economics.sql` in the same DuckDB database. Run the 12 answer files independently against those shared tables. Document table names and dependencies as the queries are implemented. See [the official definitions](../questions.md).
