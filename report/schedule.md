# Store schedule replay

Rule selected from launch weeks 1–4 using each store and weekday's total contribution.
Unprofitable combinations reopen in order of smallest loss per order until 90% of training orders are retained.
The frozen rule is applied to weeks 5–8. Closed nights save fixed costs and lose their observed orders. Customer switching is unobserved.

| Period | Open nights | Retained orders | Baseline contribution | Simulated contribution | Difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| Training | 380/448 | 90.2% | ₹-348,231 | ₹-252,123 | ₹96,108 |
| Holdout | 380/448 | 89.6% | ₹-366,662 | ₹-276,766 | ₹89,896 |

This replay evaluates historical volume and costs under the closure assumption. It does not estimate displaced demand or the causal effect of closing stores.