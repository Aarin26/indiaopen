# Validation log

| Check | Expected | Observed | Result |
| --- | ---: | ---: | --- |
| Raw status reconciliation | Total of three statuses equals 340,249 | 321,328 + 10,128 + 8,793 = 340,249 | Pass |
| Distinct cleaned deliveries | One row per order ID | 316,981 rows and 316,981 distinct IDs | Pass |
| Clean refund linkage | Zero unmatched | Zero | Pass |
| Enabled store-night count | 16 × 56 = 896 | 896 | Pass |
| Answer query execution | 12 runnable queries | 12 returned results | Pass |
| Python syntax | All scripts compile | `compileall` passed | Pass |

The dashboard has been checked for syntax and supplied with Parquet extracts. Browser interaction and public access still require verification.

| Optional feature check | Expected | Observed | Result |
| --- | --- | --- | --- |
| Schedule training target | At least 90% of training orders | 90.1% | Pass |
| All-open schedule replay | Equal historical contribution | Matched within floating-point tolerance | Pass |
| Closed-night shift | Credit only the assumed switched orders | Regression test passed | Pass |
| Frozen schedule replay | Report later-week retention, including misses | 89.5%, below target | Pass |
| Forecast coverage | Four cities, weeks 9–12 | 16 city-week rows | Pass |
| Forecast backtest | Weeks 5–8 only | Four weeks for both methods | Pass |
| Ask the Data | All 12 official questions map to the right SQL result | 12 of 12 | Pass |
| Unsupported chat request | Clarification instead of fabricated result | Regression test passed | Pass |
| Dashboard render | Bonus sections load without exceptions | Nine metric cards and no exceptions | Pass |
| Dashboard all-open preset | Historical contribution difference of zero | ₹0 on weeks 5–8 | Pass |
| Dashboard chat | A short GMV question displays a response | Two chat messages, no exception | Pass |

These checks cover local behavior. Browser interaction, final report reconciliation and public access are reserved for the final verification phase.

## Final local reconciliation on 27 December 2026

The full build reran from the supplied inputs. `scripts/audit.py` reconciled 340,249 raw rows to 316,981 distinct delivered orders, 10,005 unique matched refunds, 3,702 removed duplicate event rows and 896 store-nights. Every post-launch night order maps to a costed store-night. The new city-by-hour-band table contains 24 rows and reconciles to total contribution.

The audited count of nonnegative store-nights is 101. It replaces an early exploratory estimate of 141 that lacked the complete refund and nightly cost calculation.

`scripts/verify.py` matched all 12 published answer results to rerun SQL, reconciled 173,726 dashboard order rows to the database, and checked the first report page and all SQL source references. The nine-page PDF was rendered and its first, middle and final pages were inspected for legibility. Six automated tests passed, including a city, night, treatment-group and week filter compared with SQL. The all-open schedule preset returned ₹0 change and a GMV chat prompt returned the source answer.

Browser access was unavailable through the connected computer-use host at this stage. Public repository, dashboard and report URLs had not yet been verified.

The pinned `requirements.txt` installed into a fresh Python 3.12 environment. From that environment, the setup check, full SQL build, audit, unit economics, experiment, schedule, forecast, PDF generation, report verification and all six automated tests passed. The local Streamlit server returned HTTP 200. The dashboard's selected Mumbai night-control weeks 1–4 order count matched an independent SQL query.

After adding the report download and walkthrough link on 27 December, six tests passed again, `scripts/verify.py` again reconciled all 12 answers, 173,726 dashboard rows, 896 store-nights and nine PDF pages, and `compileall` passed. These are local checks. The public-access checks remain pending in the [release checklist](release_checklist.md).

The project was then pushed to `https://github.com/Aarin26/indiaopen` on `main`. An anonymous HTTPS request returned 200 for the repository. The direct PDF at `https://raw.githubusercontent.com/Aarin26/indiaopen/main/report/Zippto_Night_Owl_Report.pdf` returned 200, `application/octet-stream` and 99,900 bytes, matching the local file size. The dashboard URL and private-window interaction checks remain pending.

The owner deployed `https://indiaopen-4yfybmbttft3awbzmbtzd4.streamlit.app/` and confirmed it opens without login in an incognito browser window. This environment's automated HTTP request received a Streamlit authentication redirect, and its browser host was unavailable. The owner is checking key dashboard interactions in the browser; the automated redirect is retained as a limitation of external verification.

The owner then confirmed in that incognito session that the KPI cards rendered, changing City updated the numbers, the PDF download worked, the schedule simulator showed results and Ask the Data answered the night repeat-rate question without error. The experiment view and store drill-down were checked locally but not yet independently observed in the deployed browser by this environment.

| Date | Check | Expected | Observed | Independent method | Resolution | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
