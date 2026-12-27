# Free-delivery experiment

Unit of analysis is the assigned customer. Zero-order customers are included. The intervention is night delivery fee assignment. Both groups could order at night.

**Assignment:** 20,902 control and 21,098 free-delivery users. Every assigned customer appears once.
**Pre-launch balance:** orders per assigned user were 3.414 in control and 3.408 in free delivery. Difference -0.007, 95% CI [-0.065, +0.052].

### City balance

| City | Control | Free delivery | Free-delivery share |
| --- | ---: | ---: | ---: |
| Bengaluru | 7,119 | 7,255 | 50.5% |
| Gurugram | 3,798 | 3,729 | 49.5% |
| Hyderabad | 3,731 | 3,727 | 50.0% |
| Mumbai | 6,254 | 6,387 | 50.5% |

### Treatment check

| Assigned group | Night orders | Zero-fee share | Mean night fee |
| --- | ---: | ---: | ---: |
| control | 13,589 | 0.0% | ₹25.00 |
| free_delivery | 15,754 | 100.0% | ₹0.00 |

### Outcomes

| Metric | Control | Free delivery | Difference | 95% CI | p-value |
| --- | ---: | ---: | ---: | --- | ---: |
| Night-buyer conversion | 0.2118 | 0.2153 | +0.0035 | [-0.0043, +0.0114] | 0.3773 |
| Night orders per assigned user | 0.6501 | 0.7467 | +0.0966 | [+0.0670, +0.1262] | 1.661e-10 |
| Night GMV per assigned user | 308.5141 | 355.0855 | +46.5714 | [+32.0306, +61.1122] | 3.473e-10 |
| Night variable contribution per assigned user | 38.4422 | 25.7081 | -12.7341 | [-14.3469, -11.1213] | 7.309e-54 |
| Night AOV, GMV per delivered order | 474.5427 | 475.5359 | +0.9932 | [-4.4046, +6.3442] | 0.77 |

Mean-difference intervals and p-values use Welch's customer-level test. AOV is total night GMV divided by night delivered orders. Its interval and two-sided p-value use 1,200 customer bootstrap resamples per group with seed 20261227.
The contribution comparison uses variable contribution per assigned customer. Store-night fixed cost is shared across treatment groups because the stores were open for both. An equal cost per assigned customer would cancel in the group difference. The result does not estimate the effect of opening stores.

### Weekly night order frequency

| Launch week | Control orders/user | Free-delivery orders/user | Lift |
| --- | ---: | ---: | ---: |
| 1 | 0.0794 | 0.1084 | +36.6% |
| 2 | 0.0789 | 0.1003 | +27.2% |
| 3 | 0.0851 | 0.0954 | +12.0% |
| 4 | 0.0790 | 0.0904 | +14.4% |
| 5 | 0.0801 | 0.0883 | +10.2% |
| 6 | 0.0815 | 0.0917 | +12.5% |
| 7 | 0.0819 | 0.0880 | +7.5% |
| 8 | 0.0843 | 0.0842 | -0.0% |

The free-delivery effect was +0.0721 orders per assigned user in weeks 1–4 and +0.0244 in weeks 5–8. The late-minus-early change in effect was -0.0477, 95% CI [-0.0637, -0.0317]. This checks for a changing effect over the observed period. Weekly estimates are descriptive because each week has less data.
