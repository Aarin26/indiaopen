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
| Live dashboard | [Deployed URL](https://indiaopen-4yfybmbttft3awbzmbtzd4.streamlit.app/); owner reports it opens in incognito without login | Confirm filters, schedule, report download and Ask the Data in that browser session. |
| Public report | [Direct PDF](https://raw.githubusercontent.com/Aarin26/indiaopen/main/report/Zippto_Night_Owl_Report.pdf) returned HTTP 200 and 99,900 bytes anonymously | Open or download it in a private browser window before submission. |
| Submission form | Not submitted | Enter repository, dashboard and report URLs; paste the three-line summary; confirm links before submitting because the form locks them. |

The local computer-use browser host was unavailable during final verification. Anonymous HTTPS confirmed the repository and PDF are public. Automated HTTP requests to the dashboard redirected to Streamlit authentication, while the owner confirmed the dashboard opened without login in an incognito browser window. Record this distinction rather than treating the automated redirect as a passing browser check.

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
