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

| Date | Check | Expected | Observed | Independent method | Resolution | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
