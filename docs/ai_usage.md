# AI usage

AI helped draft the SQL cleaning and reporting pipeline. Verification compared raw status and timestamp counts with direct source profiling, then checked distinct order IDs and refund joins after cleaning.

A corrected error was the initial assumption that refund rows share the delivery's exact order ID. Raw inspection showed the refund ID has an `-R` suffix. The direct join matched zero refunds. After removing that suffix, every cleaned non-test refund matched a delivered order. The corrected join is in `sql/02_clean.sql`.

The initial schedule replay and margin figures remain analytical estimates. The conclusion about displaced demand is an assumption in `report/schedule.md`.

AI assisted with the schedule, forecast and guided question interface. The schedule optimizer was checked against an all-open replay and the training retention constraint. The forecast was compared with a last-week baseline using earlier weeks for each backtest prediction. The question interface was checked against all 12 official questions and an unsupported request. These checks are recorded in `tests/test_bonus.py` and `docs/validation_log.md`.

A second corrected estimate concerned profitable store-nights. An early AI-assisted exploration reported 141. The final reconciled calculation found 101 nonnegative store-nights after linking refunds and charging every enabled store-night. The audit query and corrected count are in `scripts/audit.py` and `docs/cleaning_audit.md`.

