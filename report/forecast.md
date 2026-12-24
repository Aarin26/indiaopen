# Four-week night demand forecast

Each city forecast uses delivered night orders, including zero-order store nights. Weeks 5–8 are evaluated one week at a time using only earlier observed weeks. The method with the lower overall mean absolute error is used for weeks 9–12.

| Method | Mean absolute error, city-week orders |
| --- | ---: |
| Four-week average | 31.9 |
| Last week | 24.8 |

Selected method: **Last week**.

| City | Week | Forecast orders | Sensitivity range |
| --- | ---: | ---: | ---: |
| Bengaluru | 9 | 1,223 | 1,166–1,280 |
| Bengaluru | 10 | 1,223 | 1,166–1,280 |
| Bengaluru | 11 | 1,223 | 1,166–1,280 |
| Bengaluru | 12 | 1,223 | 1,166–1,280 |
| Gurugram | 9 | 619 | 570–668 |
| Gurugram | 10 | 619 | 570–668 |
| Gurugram | 11 | 619 | 570–668 |
| Gurugram | 12 | 619 | 570–668 |
| Hyderabad | 9 | 585 | 552–618 |
| Hyderabad | 10 | 585 | 552–618 |
| Hyderabad | 11 | 585 | 552–618 |
| Hyderabad | 12 | 585 | 552–618 |
| Mumbai | 9 | 1,111 | 1,052–1,170 |
| Mumbai | 10 | 1,111 | 1,052–1,170 |
| Mumbai | 11 | 1,111 | 1,052–1,170 |
| Mumbai | 12 | 1,111 | 1,052–1,170 |

The range is forecast ± two times that city's backtest mean absolute error, clipped at zero. It is a sensitivity band, not a statistical confidence interval. Only eight post-launch weeks are available, and forecasts assume the current fee policy and store schedule remain in place.
