# Zippto Night Owl dataset (v1.1)

India AI Open, Round 2, Data Analyst (Build).

- `orders.csv`: about 340,000 raw order rows over 16 weeks (from 3 August 2026), with promo codes, delivery fees, promised and delivered minutes, refunds (negative rows, status REFUNDED) and real-world mess: duplicates, city spellings, UTC and IST timestamps mixed (`source_system`), test orders.
- `customers.csv`, `stores.csv`, `riders.csv`: dimensions.
- `experiment_assignment.csv`: each customer's group (`free_delivery` or `control`) for the night free-delivery experiment.
- `cost_sheet.json`, `cost_rider_by_hour.csv`: margin, packaging, night store and rider costs.
- `questions.md`: the 12 business questions and the definitions to use.

v1.1 adds `questions.md` and this README. The data files are unchanged from v1.

## Reproduce the analysis

Install Python 3.12, create a virtual environment and install `requirements.txt`. Run `python scripts/check_setup.py`, then `python scripts/build.py`, `python analysis/experiment.py`, `python analysis/schedule.py` and `python analysis/bonus.py`. Run the bonus regression checks with `python -m unittest discover -s tests -p "test_*.py"`. Start the dashboard with `streamlit run dashboard/app.py`.

The build writes a local DuckDB database and reviewed Parquet extracts. The files under `data/dashboard` supply the deployed dashboard. SQL answers and their results are in `report/answers.md`. The cleaning, metric and validation records are under `docs`.

The build also writes `data/dashboard/answers.json` for the guided Ask the Data interface. The schedule analysis exports a store-weekday rule and night table. The bonus analysis exports customer behavior and forecast tables. These reviewed files allow the dashboard to run without the raw CSV inputs or local DuckDB database. The interactive schedule is a scenario based on historical store nights. The chat matches questions to verified SQL results and does not generate new queries.
