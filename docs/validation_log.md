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

| Date | Check | Expected | Observed | Independent method | Resolution | Evidence |
| --- | --- | --- | --- | --- | --- | --- |
