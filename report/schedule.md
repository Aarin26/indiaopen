# Store schedule scenario

The schedule maximizes observed contribution in launch weeks 1–4 while retaining at least 90% of those weeks' night orders. It then replays the fixed schedule on weeks 5–8. All 16 stores and seven weekdays are included.

| Period | Open nights | Orders retained | Orders at risk | Retained share | Baseline contribution | Scenario contribution | Difference |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Training · weeks 1–4 | 380/448 | 13,576 | 1,487 | 90.1% | ₹-348,231 | ₹-251,814 | ₹96,416 |
| Holdout · weeks 5–8 | 380/448 | 12,777 | 1,503 | 89.5% | ₹-366,662 | ₹-277,546 | ₹89,116 |

The observed post-launch daytime variable contribution averaged ₹94.88 per delivered order. The dashboard uses this as an optional shift scenario.

The baseline assumes closed nights save their fixed store cost and lose all orders placed on those nights. The shift slider credits a chosen share of those orders with the observed daytime variable margin. It does not measure customer switching, long-term retention, or the causal impact of closing a store.
All-open replay exactly matches historical contribution. The full eight-week data was explored before the schedule was finalized, so the later-week replay is a time split and not a fully blind prospective test.
