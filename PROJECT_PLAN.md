# Zippto Night Owl — Analysis and build plan

**Deadline:** 27 December 2026, 11:59 PM IST  
**Goal:** Earn all 100 mandatory project points and pursue up to 30 bonus points. The project and the 20-minute walkthrough each account for half of the evaluation.

## Business decision

Should Zippto keep midnight delivery in all four cities, change the store schedule, or stop the service? Separately, does waiving the delivery fee generate enough additional business to justify its cost?

Prioritize data quality, unit economics, the 12 answers and the experiment. Together they carry **70 points** and supply the evidence for the dashboard and CFO memo. The optional features are built and locally verified. Public links and final access checks remain release work.

## Build order

| Target date (IST) | Phases | Completion milestone |
|---|---|---|
| 24 Dec | 1–3 | Reproducible setup, audited orders and reconciled costs |
| 25 Dec | 4–5 | All 12 SQL answers and experiment results independently checked |
| 26 Dec | 6–7 | All seven mandatory requirements accessible and verified on the live project |
| 26–27 Dec | 8–11 | Add optional analyses in order while time allows |
| 27 Dec | 12 | Reserve the final hours for verification, rehearsal and submission |

Start the AI log in Phase 1. Close each phase only after its checkpoints pass and its evidence is recorded. If a check fails, log the discrepancy and rerun affected downstream calculations after correcting it. If time runs short, go directly from the last verified release to Phase 12. Never skip mandatory work.

## Project structure

The original v1.1 inputs stay in the root. The public repository excludes raw data and local working files. Reviewed dashboard extracts are committed so the app can run without the original inputs. SQL and Python generate the analysis and reports.

```text
india open/
├── README.md, questions.md, PROJECT_PLAN.md, requirements.txt
├── *.csv, cost_sheet.json      Original inputs
├── .gitignore                  Local data, caches and secrets
├── scripts/                    Setup, build, audit, report and verification
├── docs/
│   ├── cleaning_audit.md
│   ├── metrics.md
│   ├── analysis_log.md
│   ├── validation_log.md
│   └── ai_usage.md
├── data/
│   ├── work/                   Local intermediate tables
│   └── dashboard/              Reviewed extracts included in the release
├── sql/
│   ├── 01_quality.sql
│   ├── 02_clean.sql
│   ├── 03_economics.sql
│   ├── 04_city_hour_economics.sql
│   └── answers/                One query per question
├── analysis/
│   ├── experiment.py
│   ├── unit_economics.py
│   ├── schedule.py
│   ├── ask_data.py
│   └── bonus.py
├── dashboard/app.py
├── report/
│   ├── answers.md, cfo_memo.md, experiment.md
│   ├── schedule.md, daytime.md, forecast.md, unit_economics.md
│   ├── FINAL_REPORT.md, Zippto_Night_Owl_Report.pdf
│   └── submission_summary.md
└── tests/                      Automated validation scenarios
```

Run `python scripts/check_setup.py` from the root to verify the supplied files and question mapping. Record the analysis dependencies and execution commands in the repository README as implementation progresses.

## Documentation throughout the project

Update the documentation in the same commit as each analysis change. Keep the original dataset README and [official questions](questions.md) available. Use the following records as the project grows.

| Record | What to capture |
|---|---|
| Repository README | Data version, setup, dependencies, commands to reproduce the analysis, output locations and public links |
| Cleaning audit | Issue, detection query, affected rows, example, correction, counts before and after, and remaining uncertainty |
| Metric definitions | Formula, units, population, date range, numerator, denominator, exclusions and treatment of missing values |
| Analysis log | Date, question, hypothesis, query or script, result, interpretation, limitations and decision |
| Validation log | Expected result, observed result, independent check, discrepancies and resolution |
| AI usage log | Task, AI suggestion, verification method, evidence, correction and what was adopted |

For every chart and report figure, identify the query or script that generated it. Record assumptions when making them. Preserve failed checks and explain how they were resolved. Use real development commits across the remaining workdays.

## Mandatory build

### Phase 1 — Reproducible setup

**Goal** — Make the analysis repeatable from a fresh checkout and the supplied v1.1 files.

- [x] Initialize Git, check ignored files, publish the public repository and record genuine progress commits.
- [x] Set up a Python environment with DuckDB, pandas, SciPy, Streamlit and Plotly. Pin tested dependencies and run the setup checker.
- [x] Record file names, version, row counts, column types and key relationships. Confirm that all seven inputs and 12 question mappings are present.
- [x] Document the commands to rebuild from raw inputs and run tests. Start the [AI log](docs/ai_usage.md) with actual assistance and verification.

**Evidence** — README setup instructions, input inventory and a successful setup check in the [validation log](docs/validation_log.md).

### Phase 2 — Clean and reconcile the data

**Goal** — Produce one trustworthy row per delivered order while preserving raw counts for Q10 and Q11.

**Evidence** — [Cleaning audit](docs/cleaning_audit.md), raw-to-clean count reconciliation and tests for UTC rollover, 00:00, 03:59:59, 04:00 and launch midnight.

### M1 — Data quality · 12 points

- [x] Profile raw files before filtering. Count UTC rows in the original orders file and check timestamp formats against source systems.
- [x] Identify exact duplicates and conflicting records separately. Preserve legitimate refund rows that share an order ID with a delivery. Record the duplicate count and the rule used.
- [x] Standardize city names against the store lookup, exclude test orders and convert UTC to IST before assigning dates or hours.
- [x] Aggregate negative refunds by order ID and link them to delivered orders. Check unmatched refunds, repeated joins, missing keys and inconsistent values.
- [x] Reconcile raw rows to final delivered orders. Explain overlapping issue counts and verify that each delivered order appears once.

### Phase 3 — Calculate contribution

**Goal** — Determine where night delivery covers its operating costs and explain each step from GMV to contribution.

**Evidence** — [Metric definitions](docs/metrics.md), city and hour breakdown, manual checks and a zero-order test case. Verify that day and night totals sum to the launch total.

### M2 — Unit economics · 18 points

- [x] Use all 16 weeks for the cleaned delivery count. For launch metrics, start at 28 September 2026, 00:00 IST. Classify orders placed from 00:00 inclusive to 04:00 exclusive as night.
- [x] Apply the [cost sheet](cost_sheet.json). Net revenue = 22% × (GMV − discount − linked refund) + delivery fee. Subtract the [hourly rider cost](cost_rider_by_hour.csv), ₹7 packaging and applicable night store costs.
- [x] Build a calendar for all 16 enabled stores across 56 nights. Verify 896 store-nights and ₹2,060,800 in fixed costs, including nights with zero orders.
- [x] Calculate contribution per order as total contribution divided by delivered orders. Show the breakdown by city and hour band. Document how shared fixed costs are allocated under filters and reconcile totals.
- [x] Independently recalculate a sample order and a full store-night. Recheck the preliminary finding of 141 break-even nights before quoting it.

### Phase 4 — Answer the 12 questions

**Goal** — Produce a reproducible answer key that the judges can inspect and rerun.

**Evidence** — [Answer table](report/answers.md) and validation log with a second calculation for each answer. For Q12 start with all assigned customers, left join night counts and compute lift as 100 × (free ÷ control − 1).

### M3 — Answer table · 20 points

- [x] Create one row per official question with its answer, units, period and complete runnable SQL. Include the table in the report and make it accessible from the dashboard.
- [ ] Check the city ranking, day/night comparisons, repeat rate and experiment denominators independently. Use refund amounts as positive magnitudes when subtracting from GMV or calculating refund rates.
- [x] Generate the report and dashboard from the same results. Round only for display.

#### The 12 official business questions

1. How many **delivered orders** are there after cleaning (all 16 weeks)?
2. What is the **net GMV** (GMV minus refunds) by city since launch? Rank the cities.
3. What **share of orders** since launch are night orders (%)?
4. What is the **average order value** (GMV) of night orders and of day orders since launch?
5. What is the **on-time %** (delivered within the promised minutes) for night and for day orders since launch?
6. What is the **contribution margin per order** for night and for day orders since launch (net revenue after discounts, minus rider cost, packaging and night store cost, including store-nights with no orders)?
7. Which **city** has the most negative contribution margin per night order?
8. What is the **night repeat rate**: of customers with at least one night order since launch, what % placed 2 or more?
9. What is the **refund rate** (refunded GMV as % of GMV) for night and for day orders since launch?
10. How many **duplicate order rows** did you remove?
11. How many **raw rows** have timestamps stamped in UTC?
12. Experiment: how many **night orders per assigned user** did the free-delivery group and the control group place since launch, and what is the % lift?

Each question maps to the SQL file with the same number in [sql/answers](sql/answers). The [answer template](report/answers.md) links each question to its query.

### Phase 5 — Evaluate the experiment

**Goal** — Estimate how fee assignment affects order frequency and whether the effect persists.

**Evidence** — Group balance table, effect estimates, weekly chart and [analysis log](docs/analysis_log.md) with sample sizes, random seed, assumptions and limitations. Reconcile frequency and lift with Q12.

### M4 — Free-delivery experiment · 20 points

- [x] Verify assignment uniqueness, group sizes, city mix and pre-launch ordering balance. Check actual fee treatment against assignment.
- [x] Compare assigned groups on night-buyer conversion, orders per assigned user, average order value and contribution. Include zero-order users in conversion, frequency and contribution per assigned user.
- [x] Report absolute differences, relative lift where defined, 95% confidence intervals and significance. Resample customers within each group for ratio metrics so repeat orders stay together. Explain how shared store costs affect the margin comparison.
- [x] Plot weekly effects and compare early and late weeks to investigate novelty. Explain uncertainty and distinguish the fee waiver's effect from the effect of launching night delivery.

### Phase 6 — Deploy the dashboard

**Goal** — Let judges follow a headline number down to a store and inspect the source calculation.

**Evidence** — Public URL, tested filter combinations and matching SQL results in the validation log.

### M5 — Live dashboard · 12 points

- [x] Publish reviewed extracts. Recompute ratios and distinct customers for each selection. Keep the official answers fixed to their prescribed populations and label them separately from filtered charts.
- [x] Include the audit, cost breakdown, SQL answers, experiment results, report download and AI record in the dashboard. Run locally with only reviewed extracts.

- [x] Build a Streamlit dashboard with orders, GMV, average order value, contribution per order, repeat rate and on-time percentage.
- [x] Support city, hour band, week and experiment-group filters with store drill-down. Show the active date range, metric definitions and clear empty states.
- [x] Test representative filter combinations against SQL.
- [x] Verify the deployed dashboard opens without login in a private browser window; the owner confirmed this and tested key controls.

### Phase 7 — Complete the mandatory release

**Goal** — Give the CFO a defensible recommendation and make all seven requirements easy for judges to find.

**Evidence** — One-page [CFO memo](report/cfo_memo.md) embedded in the report and linked to the supporting calculations.

### M6 — CFO memo · 10 points

- [x] Include a one-page memo in the report with a decision, three verified pieces of evidence, risks and the next action. Explain what evidence would change the recommendation.

### M7 — AI judgment · 8 points

- [x] Document specific AI assistance, how it was checked and one genuine error with the corrected result. Keep evidence as the work progresses.

### Mandatory release checks

- [x] Assemble the report with the memo, cleaning audit, margin calculation, complete SQL answers, experiment findings, limitations and AI judgment.
- [ ] Open the repository, live dashboard and report in a private browser. Record a link and passing check for M1 through M7 individually.
- [ ] Save the verified commit and deployment version after final release checks.

## Optional work in priority order

### Phase 8 — Store schedule simulator

**Goal** — Test whether a different opening schedule could improve contribution while preserving demand.

- [x] Implement the following schedule rule and record the chosen grid before evaluating it.

**Store schedule simulator.** Let users toggle a 16-store × 7-day schedule or maximize contribution while retaining at least 90% of historical night orders by default. Choose the schedule using launch weeks 1–4 and freeze it before evaluating weeks 5–8. Compare against keeping every store open. Show contribution change, orders at risk and whether the target held.

Assume closed nights save ₹2,300 and lose their orders in the baseline scenario. Let users vary the share shifting to daytime and explain the assumed daytime margin. Label these as scenarios. Verify that the all-open schedule reproduces the historical results.

- [x] Confirm the all-open replay matches actual contribution. Report the held-out order retention and contribution difference even if the target fails.
- [x] Separate the frozen evaluation from exploratory slider changes. Document any prior visibility into the full eight weeks and avoid claims of a fully blind test.

**Evidence** — Saved schedule, assumptions, weekly comparisons and sensitivity table in the analysis log.

### Phase 9 — Daytime ordering and the cost of customer growth

**Goal** — Quantify whether higher daytime activity could offset the cost of the fee waiver.

- [x] Compare pre- and post-launch daytime orders per customer for night buyers and other customers. Describe selection bias and unequal exposure for recent signups.
- [x] Estimate the daytime effect separately using all assigned users in each randomized group, including zero-order customers.
- [x] Divide the loss in night contribution per assigned user by the increase in night conversion to estimate cost per additional buyer. Flag unstable or nonpositive conversion gains. If contribution rises, report the gain directly.
- [x] When daytime contribution per order is positive, calculate the extra daytime orders needed to recover any loss. Compare required and observed changes on the same per-assigned-user basis.

**Evidence** — Cohort table, randomized differences with confidence intervals and a break-even calculation with limitations.

### Phase 10 — Four-week demand forecast

**Goal** — Estimate weekly night orders by city for the next four weeks under the current operating policy.

- [x] Include zero-demand nights. Compare a trailing four-week average with a last-week baseline using only data available at each forecast date.
- [x] Evaluate weeks 5–8 from a week 4 cutoff. Report absolute errors by city and mean absolute error overall. Use the better method on all eight weeks for the forward forecast.
- [x] Show a sensitivity range and explain how the short history limits confidence.

**Evidence** — Forecast table, dated training windows, baseline errors and chart separating observed and projected orders.

### Phase 11 — Ask the data

**Goal** — Let judges ask a business question and verify the result against the same calculations used in the dashboard.

- [x] Map the 12 official questions to approved results and source SQL. Show the result and applicable period.
- [x] Ask for clarification on ambiguous or unsupported questions. The guided interface uses no credentials or external service.
- [x] Compare responses with all 12 official results and test a city follow-up and unsupported request.

**Evidence** — Example conversations and expected versus observed results in the validation log.

## Phase 12 — Final verification and submission

**Goal** — Deliver a reproducible project and confidently explain the decisions in 20 minutes.

- [x] Rebuild from the documented inputs and rerun every mandatory check after optional changes.
- [x] Update the report with verified optional findings, label scenario assumptions and confirm the memo still fits one page.
- [ ] Record final URLs, commit, check date and remaining limitations in the validation log.

## Final submission checks

- [x] Public repository with reproducible SQL, documentation and genuine commit history.
- [x] Live dashboard and report accessible without login. The owner checked the dashboard in incognito; anonymous HTTPS checked the repository and PDF. Reopen all three links immediately before submitting because links lock after submission.
- [x] Three-line summary within 600 characters covering what was built, how it works and what comes next.
- [ ] Rehearse the walkthrough using one cleaning decision, one margin calculation, one experiment limitation and the schedule test if included. Be ready to explain every submitted line of code.
