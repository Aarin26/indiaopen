# AI usage

AI helped draft the SQL cleaning and reporting pipeline. Verification compared raw status and timestamp counts with direct source profiling, then checked distinct order IDs and refund joins after cleaning.

A corrected error was the initial assumption that refund rows share the delivery's exact order ID. Raw inspection showed the refund ID has an `-R` suffix. The direct join matched zero refunds. After removing that suffix, every cleaned non-test refund matched a delivered order. The corrected join is in `sql/02_clean.sql`.

The initial schedule replay and margin figures remain analytical estimates. The conclusion about displaced demand is an assumption in `report/schedule.md`.

| Date | Task | AI suggestion | Verification and evidence | Correction | Decision |
| --- | --- | --- | --- | --- | --- |

Link the original output and corrected calculation for a verified error.
