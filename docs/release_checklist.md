# Release and submission record

## Verified locally on 27 December 2026

- Rebuilt the full analysis from the supplied v1.1 input files in a fresh Python 3.12 environment with the pinned dependencies.
- Reran the cleaning audit, economics, 12 official SQL answers, experiment, schedule, daytime analysis and forecast.
- `scripts/verify.py` reconciled all 12 answers, 173,726 dashboard order rows, 896 store-nights and the nine-page report.
- Six automated tests passed, including a filtered dashboard selection checked against independent SQL. The Streamlit server returned HTTP 200 locally.
- The CFO memo occupies the first page of [the PDF report](../report/Zippto_Night_Owl_Report.pdf). The PDF pages were rendered and visually checked.
- The [three-line submission summary](../report/submission_summary.md) is 437 characters, below the 600-character limit.

## Public release status

| Item | Current state | Required check |
| --- | --- | --- |
| Public repository | `main` pushed to [Aarin26/indiaopen](https://github.com/Aarin26/indiaopen); anonymous HTTPS returned 200 | Open the repository in a private browser window before submission. |
| Live dashboard | [Deployed URL](https://indiaopen-4yfybmbttft3awbzmbtzd4.streamlit.app/); owner confirmed anonymous incognito access, KPI rendering, City filter, report download, schedule results and Ask the Data response | Check the experiment view and a store drill-down during the walkthrough. |
| Public report | [Direct PDF](https://raw.githubusercontent.com/Aarin26/indiaopen/main/report/Zippto_Night_Owl_Report.pdf) returned HTTP 200 and 99,900 bytes anonymously | Open or download it in a private browser window before submission. |
| Submission form | Not submitted | Enter repository, dashboard and report URLs; paste the three-line summary; confirm links before submitting because the form locks them. |

The local computer-use browser host was unavailable during final verification. Anonymous HTTPS confirmed the repository and PDF are public. Automated HTTP requests to the dashboard redirected to Streamlit authentication, while the owner confirmed the dashboard and tested controls worked without login in an incognito browser window. The automated redirect remains an external verification limitation.

## Mandatory requirement evidence

| Requirement | Submitted evidence | Local or live check |
| --- | --- | --- |
| M1 Data quality | [Cleaning audit](cleaning_audit.md), [quality SQL](../sql/01_quality.sql) | Raw-to-clean counts and UTC, refund, city and duplicate reconciliations passed. |
| M2 Unit economics | [Metric definitions](metrics.md), [city/hour results](../report/unit_economics.md) | 896 store-nights and total contribution reconciled. |
| M3 Twelve questions | [Answers with SQL](../report/answers.md) | All 12 queries reran and matched the published results. |
| M4 Experiment | [Experiment readout](../report/experiment.md) | Assignment, prelaunch balance, treatment compliance, intervals and weekly effects checked. |
| M5 Dashboard | [Live app](https://indiaopen-4yfybmbttft3awbzmbtzd4.streamlit.app/) | Local filter matched SQL; owner confirmed live KPIs, City filter and bonus interactions in incognito. |
| M6 CFO memo | [One-page memo](../report/cfo_memo.md), [PDF](../report/Zippto_Night_Owl_Report.pdf) | Memo fills page one of the checked nine-page PDF. |
| M7 AI judgment | [AI record](ai_usage.md) | Contains assistance, verification and a corrected error. |

## Link check after publication

1. Open the repository URL in a private browser window. Confirm the SQL files, report, README, dashboard entrypoint and commit history are visible.
2. Open the dashboard URL in the same private window. Check a city/night filter, one store drill-down, the experiment tab, the all-open schedule preset, the report download and a supported Ask the Data question.
3. Open the direct PDF report URL in the private window. Confirm the first page is the CFO memo and that the 12 answers and their SQL appear later in the report.
4. Record the three URLs, deployed commit hash, check time and any exceptions in [the validation log](validation_log.md).

## Submission fields

- Repository: https://github.com/Aarin26/indiaopen
- Live dashboard: https://indiaopen-4yfybmbttft3awbzmbtzd4.streamlit.app/
- Report: https://raw.githubusercontent.com/Aarin26/indiaopen/main/report/Zippto_Night_Owl_Report.pdf
- What you built, in three lines: [submission summary](../report/submission_summary.md).
