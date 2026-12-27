# Zippto Night Owl

An evidence-led decision on Zippto's midnight delivery economics for India AI Open Round 2. The project includes a reproducible data audit, 12 SQL answers, customer-level experiment analysis, a public-ready dashboard, and a CFO recommendation. [Read the consolidated report](report/FINAL_REPORT.md) or [download the PDF](report/Zippto_Night_Owl_Report.pdf).

## Decision in brief

Pilot a reduced night store schedule while keeping the service. Night contribution is −₹24.36 per delivered order after store-night costs. Free delivery increases night ordering but reduces variable contribution by ₹12.73 per assigned user. A proposed schedule improves historical contribution in a later-week replay, subject to a live demand-retention guardrail. The [one-page memo](report/cfo_memo.md) explains the evidence and risks.

## Supplied dataset

India AI Open, Round 2, Data Analyst (Build), dataset v1.1.

- `orders.csv`: about 340,000 raw order rows over 16 weeks (from 3 August 2026), with promo codes, delivery fees, promised and delivered minutes, refunds (negative rows, status REFUNDED) and real-world mess: duplicates, city spellings, UTC and IST timestamps mixed (`source_system`), test orders.
- `customers.csv`, `stores.csv`, `riders.csv`: dimensions.
- `experiment_assignment.csv`: each customer's group (`free_delivery` or `control`) for the night free-delivery experiment.
- `cost_sheet.json`, `cost_rider_by_hour.csv`: margin, packaging, night store and rider costs.
- `questions.md`: the 12 business questions and the definitions to use.

The official v1.1 release added `questions.md`. The input files are unchanged from v1.

## Reproduce the analysis

The seven original input files are excluded from the public repository. Download the official Zippto Night Owl v1.1 dataset from the challenge page and place `orders.csv`, `customers.csv`, `stores.csv`, `riders.csv`, `experiment_assignment.csv`, `cost_sheet.json` and `cost_rider_by_hour.csv` in the repository root.

Install Python 3.12, create a virtual environment and install `requirements.txt`. Run `python scripts/check_setup.py`, then `python scripts/build.py`, `python scripts/audit.py`, `python analysis/unit_economics.py`, `python analysis/experiment.py`, `python analysis/schedule.py` and `python analysis/bonus.py`. Generate the consolidated report with `python scripts/make_report.py` and check its PDF with `python scripts/check_report.py`. Run `python scripts/verify.py` and `python -m unittest discover -s tests -p "test_*.py"` for numerical and dashboard checks. Start the dashboard with `streamlit run dashboard/app.py`.

The build writes a local DuckDB database and reviewed Parquet extracts. The files under `data/dashboard` supply the deployed dashboard. SQL answers and their results are in `report/answers.md`. The cleaning, metric and validation records are under `docs`.

The build also writes `data/dashboard/answers.json` for the guided Ask the Data interface. The schedule analysis exports a store-weekday rule and night table. The bonus analysis exports customer behavior and forecast tables. These reviewed files allow the dashboard to run without the raw CSV inputs or local DuckDB database. The interactive schedule is a scenario based on historical store nights. The chat matches questions to verified SQL results and does not generate new queries.

The consolidated submission report is `report/FINAL_REPORT.md` and `report/Zippto_Night_Owl_Report.pdf`. Its first page contains the CFO memo, followed by the audit, cost build-up, all 12 answers with SQL, experiment and bonus analyses.

The [20-minute walkthrough guide](docs/walkthrough.md) maps the business decision to the audit, cost build-up, experiment, schedule and source code.

## Dashboard deployment

The [public repository](https://github.com/Aarin26/indiaopen) uses the `main` branch. The [live dashboard](https://indiaopen-4yfybmbttft3awbzmbtzd4.streamlit.app/) is deployed from `dashboard/app.py`. The committed `data/dashboard` extracts let the app run without the original CSV files. Keep `requirements.txt` and `.streamlit/config.toml` at the repository root. The [direct PDF report](https://raw.githubusercontent.com/Aarin26/indiaopen/main/report/Zippto_Night_Owl_Report.pdf) is publicly downloadable. Open all final links in a private browser window before submitting them.
