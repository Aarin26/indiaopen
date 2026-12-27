# Unit economics by city and order hour

Since launch, delivered orders only. The 00–03 band is night. Net revenue is 22% × (GMV − discount − refund) + delivery fee. Contribution subtracts the hourly rider cost, ₹7 packaging and every enabled store-night's ₹2,300 cost.
Each city's full night store cost is assigned to its 00–03 band, including costs on nights with no orders. It is never charged to daytime bands.

| City | IST hours | Orders | Net revenue/order | Rider/order | Packaging/order | Store cost/order | Contribution/order |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Bengaluru | 00–03 night | 10,070 | ₹111.47 | ₹58.00 | ₹7.00 | ₹51.16 | ₹-4.69 |
| Bengaluru | 04–07 | 1,432 | ₹139.93 | ₹34.00 | ₹7.00 | ₹0.00 | ₹98.93 |
| Bengaluru | 08–11 | 8,835 | ₹135.77 | ₹34.00 | ₹7.00 | ₹0.00 | ₹94.77 |
| Bengaluru | 12–17 | 16,608 | ₹137.73 | ₹34.00 | ₹7.00 | ₹0.00 | ₹96.73 |
| Bengaluru | 18–21 | 16,847 | ₹135.65 | ₹34.00 | ₹7.00 | ₹0.00 | ₹94.65 |
| Bengaluru | 22–23 | 4,957 | ₹135.48 | ₹42.00 | ₹7.00 | ₹0.00 | ₹86.48 |
| Gurugram | 00–03 night | 5,239 | ₹109.85 | ₹58.00 | ₹7.00 | ₹98.34 | ₹-53.49 |
| Gurugram | 04–07 | 789 | ₹134.37 | ₹34.00 | ₹7.00 | ₹0.00 | ₹93.37 |
| Gurugram | 08–11 | 4,624 | ₹137.03 | ₹34.00 | ₹7.00 | ₹0.00 | ₹96.03 |
| Gurugram | 12–17 | 8,958 | ₹137.49 | ₹34.00 | ₹7.00 | ₹0.00 | ₹96.49 |
| Gurugram | 18–21 | 8,788 | ₹137.11 | ₹34.00 | ₹7.00 | ₹0.00 | ₹96.11 |
| Gurugram | 22–23 | 2,611 | ₹137.24 | ₹42.00 | ₹7.00 | ₹0.00 | ₹88.24 |
| Hyderabad | 00–03 night | 5,061 | ₹112.12 | ₹58.00 | ₹7.00 | ₹101.80 | ₹-54.67 |
| Hyderabad | 04–07 | 768 | ₹139.57 | ₹34.00 | ₹7.00 | ₹0.00 | ₹98.57 |
| Hyderabad | 08–11 | 4,755 | ₹134.80 | ₹34.00 | ₹7.00 | ₹0.00 | ₹93.80 |
| Hyderabad | 12–17 | 8,818 | ₹136.78 | ₹34.00 | ₹7.00 | ₹0.00 | ₹95.78 |
| Hyderabad | 18–21 | 8,684 | ₹137.00 | ₹34.00 | ₹7.00 | ₹0.00 | ₹96.00 |
| Hyderabad | 22–23 | 2,556 | ₹138.17 | ₹42.00 | ₹7.00 | ₹0.00 | ₹89.17 |
| Mumbai | 00–03 night | 8,973 | ₹110.08 | ₹58.00 | ₹7.00 | ₹57.42 | ₹-12.34 |
| Mumbai | 04–07 | 1,340 | ₹135.09 | ₹34.00 | ₹7.00 | ₹0.00 | ₹94.09 |
| Mumbai | 08–11 | 8,002 | ₹136.58 | ₹34.00 | ₹7.00 | ₹0.00 | ₹95.58 |
| Mumbai | 12–17 | 15,250 | ₹136.51 | ₹34.00 | ₹7.00 | ₹0.00 | ₹95.51 |
| Mumbai | 18–21 | 15,229 | ₹136.89 | ₹34.00 | ₹7.00 | ₹0.00 | ₹95.89 |
| Mumbai | 22–23 | 4,532 | ₹136.84 | ₹42.00 | ₹7.00 | ₹0.00 | ₹87.84 |

The 16 enabled stores incurred ₹2,060,800 across 896 store-nights. The 24 city-hour-band rows reconcile to total contribution. The night band contains 29,343 delivered orders. Detailed calculation is in `sql/04_city_hour_economics.sql`.
