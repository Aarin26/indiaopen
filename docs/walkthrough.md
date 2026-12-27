# 20-minute walkthrough guide

Use the live dashboard and the [consolidated report](../report/FINAL_REPORT.md). Numbers below come from the checked release; use the dashboard filters to show how selected subsets differ from official all-city answers.

| Time | Show | Explain |
| --- | --- | --- |
| 0–2 min | CFO memo and dashboard headline | Keep night delivery, pilot a narrower store schedule, and do not expand free delivery yet. |
| 2–5 min | Cleaning audit | Start with 340,249 raw rows. Preserve refund events, remove 3,702 duplicate event rows, normalize UTC to IST before the 00:00–04:00 classification, exclude tests and reconcile to 316,981 distinct delivered orders across 16 weeks. |
| 5–8 min | Unit economics and city/hour view | Net revenue = 22% × (GMV − discount − linked refund) + delivery fee. Subtract local-hour rider cost and ₹7 packaging. Then subtract ₹2,300 for every enabled store-night, including zero-order nights. The 896 nights cost ₹2,060,800. Since launch, night contribution is −₹24.36 per delivered order. |
| 8–11 min | Official answer table and SQL | Show one result with its runnable query. Explain that the dashboard filters are exploratory while the official answers use the specified full populations and date ranges. |
| 11–15 min | Experiment | Assignment is unique and balanced. Compare all assigned users, including those with zero orders. Free delivery adds 0.0966 night orders per assigned user (95% CI +0.0670 to +0.1262), but reduces variable contribution by ₹12.73 per assigned user. The night-buyer conversion and AOV intervals include zero. The weekly frequency effect weakens later. |
| 15–18 min | Store schedule and bonus views | Explain that a store-weekday rule trained on weeks 1–4 improves contribution by ₹89,116 when replayed on weeks 5–8, but retains only 89.5% of orders, below its 90% target. Show the all-open replay and the switching assumption slider. Briefly show the four-week forecast and grounded Ask the Data answers. |
| 18–20 min | Risks, AI record and next action | A live pilot must measure displaced orders, retention and service quality. Point to a specific AI error in the audit log and explain the independent SQL and reconciliation checks. |

## Likely questions

**Why convert timestamps before applying the night window?** UTC 18:30 is IST 00:00 the next day. Classifying the raw hour would put some night orders into the wrong date and period. The audit checks the 00:00 and 04:00 boundaries.

**Why count zero-order store-nights?** An enabled store still incurs its fixed night cost. Dividing only variable costs by orders would overstate profitability. The cost sheet and 16 stores × 56 nights establish the 896-night denominator.

**Can the experiment prove that night delivery itself is profitable?** No. Both assigned groups had night service. Assignment identifies the effect of waiving the fee, while the service launch and store schedule are separate decisions. Shared store costs are not assigned causally to either group.

**Could the fee result be wrong?** Check group uniqueness, city and prelaunch balance, treatment compliance, zero-order customers, customer-level uncertainty and weekly effects. The reported variable-contribution effect is robust within this eight-week sample, but it does not include unmeasured long-term retention.

**Is the proposed schedule ready to deploy?** It is a scenario. The later-week replay missed its 90% order-retention target, and the full eight-week data was inspected during development. Run a controlled pilot with a demand-retention guardrail before changing all stores.

## Source map

- Cleaning and boundary rules: [audit](cleaning_audit.md), [quality SQL](../sql/01_quality.sql), [clean SQL](../sql/02_clean.sql).
- Revenue and costs: [metric definitions](metrics.md), [economics SQL](../sql/03_economics.sql), [city/hour SQL](../sql/04_city_hour_economics.sql).
- Official answers: [12 results and queries](../report/answers.md) and [individual SQL files](../sql/answers/).
- Experiment: [analysis](../report/experiment.md) and [script](../analysis/experiment.py).
- Schedule and forecast: [schedule](../report/schedule.md), [forecast](../report/forecast.md).
- Reconciliation and AI judgment: [validation log](validation_log.md), [AI record](ai_usage.md).
