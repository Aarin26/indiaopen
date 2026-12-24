# Metric definitions

Night covers local IST times from 00:00 inclusive through 03:59:59. Launch begins 28 September 2026 at 00:00 IST. Each delivered order counts once. Refund GMV is stored as a positive magnitude on the linked order.

Net GMV = GMV − refund. Net revenue = 0.22 × (GMV − discount − refund) + delivery fee. Variable contribution subtracts the rider cost for the local order hour and ₹7 packaging. Total night contribution also subtracts ₹2,300 for each enabled store-night, including nights with no orders. Contribution per order divides total contribution by delivered orders.

Repeat rate uses customers with at least one night order as the denominator. Experiment frequency uses all assigned customers, including those with zero orders. Dashboard contribution for a single experiment group excludes shared store costs because no causal allocation by group is observed.

| Metric | Population and period | Formula and units | Denominator | Exclusions | Missing values | Source query |
| --- | --- | --- | --- | --- | --- | --- |

Document how fixed costs are allocated for each dashboard filter.
