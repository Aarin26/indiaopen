# Metric definitions

Night covers local IST times from 00:00 inclusive through 03:59:59. Launch begins 28 September 2026 at 00:00 IST. Each delivered order counts once. Refund GMV is stored as a positive magnitude on the linked order.

Net GMV = GMV − refund. Net revenue = 0.22 × (GMV − discount − refund) + delivery fee. Variable contribution subtracts the rider cost for the local order hour and ₹7 packaging. Total night contribution also subtracts ₹2,300 for each enabled store-night, including nights with no orders. Contribution per order divides total contribution by delivered orders.

Repeat rate uses customers with at least one night order as the denominator. Experiment frequency uses all assigned customers, including those with zero orders. Dashboard contribution for a single experiment group excludes shared store costs because no causal allocation by group is observed.

The schedule scenario replays each enabled store-night under a weekly open or closed rule. An open night keeps observed contribution. A closed night has zero night contribution. An optional share of observed closed-night orders receives the post-launch daytime average variable contribution, which is an explicit switching assumption. Retained share divides orders on open nights by all observed night orders in the same period.

Daytime cohort comparisons use pre- and post-launch eight-week windows and classify a night buyer from post-launch behavior. Randomized daytime comparisons use every assigned user, including zero-order users. The forecast predicts city-level weekly night orders, selects the method with lower backtest mean absolute error and shows a sensitivity range based on twice each city's backtest error.

| Metric | Population and period | Formula and units | Denominator | Exclusions | Missing values | Source query |
| --- | --- | --- | --- | --- | --- | --- |

Document how fixed costs are allocated for each dashboard filter.
