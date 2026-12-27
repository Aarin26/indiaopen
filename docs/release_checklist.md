# Release and submission record

## Verified locally on 27 December 2026

- Rebuilt the full analysis from the supplied v1.1 input files in a fresh Python 3.12 environment with the pinned dependencies.
- Reran the cleaning audit, economics, 12 official SQL answers, experiment, schedule, daytime analysis and forecast.
- `scripts/verify.py` reconciled all 12 answers, 173,726 dashboard order rows, 896 store-nights and the nine-page report.
- Six automated tests passed, including a filtered dashboard selection checked against independent SQL. The Streamlit server returned HTTP 200 locally.
- The CFO memo occupies the first page of [the PDF report](../report/Zippto_Night_Owl_Report.pdf). The PDF pages were rendered and visually checked.
- The [three-line submission summary](../report/submission_summary.md) is 437 characters, below the 600-character limit.

## Public release still pending

| Item | Current state | Required check |
| --- | --- | --- |
| Public repository | No remote is configured | Push the verified commits to a public GitHub repository and open it without signing in. |
| Live dashboard | Runs locally; no public deployment | Deploy `dashboard/app.py` from the repository on Streamlit Community Cloud. Test filters, schedule, report download and Ask the Data in a private browser window. |
| Public report | PDF is committed locally | Use the public repository's PDF URL and verify direct viewing or download without signing in. |
| Submission form | Not submitted | Enter repository, dashboard and report URLs; paste the three-line summary; confirm links before submitting because the form locks them. |

The local computer-use browser host was unavailable during final verification. A public repository URL and a connected publishing path are required to perform the external access checks. Do not mark those checks passed based on the local HTTP result.

## Link check after publication

1. Open the repository URL in a private browser window. Confirm the SQL files, report, README, dashboard entrypoint and commit history are visible.
2. Open the dashboard URL in the same private window. Check a city/night filter, one store drill-down, the experiment tab, the all-open schedule preset, the report download and a supported Ask the Data question.
3. Open the direct PDF report URL in the private window. Confirm the first page is the CFO memo and that the 12 answers and their SQL appear later in the report.
4. Record the three URLs, deployed commit hash, check time and any exceptions in [the validation log](validation_log.md).

## Submission fields

- Repository: pending public URL.
- Live dashboard: pending public URL.
- Report: pending public URL.
- What you built, in three lines: [submission summary](../report/submission_summary.md).
