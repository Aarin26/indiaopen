# Analysis log

## Dashboard presentation update

The dashboard adopts a slate, navy and teal palette, white KPI cards, and clear business labels. The order chart names its axes and uses consistent city colors. A Streamlit render check reported six metrics, four filters and no application exceptions. A visual browser review remains pending.

The subsequent user screenshot showed poor sidebar contrast, truncated KPI values and a day/night chart with mismatched scale. Filters now use three dropdowns and one week slider. KPI cards are displayed in two rows of three. Day and night charts use independent axes. The Streamlit render check passed with six metrics, three dropdowns, one slider and no exceptions. Browser access was unavailable for a fresh screenshot.

## Optional analysis

The store schedule optimizer fits 112 store-weekday choices to weeks 1–4 with a 90% order-retention constraint. The frozen rule retained 89.5% of orders and improved historical contribution by ₹89,116 in weeks 5–8 under the closure assumption. The full eight weeks were explored before this version, so the later-week replay is a time split rather than a prospective blind trial.

The randomized daytime ordering difference was +0.033 orders per assigned user, with a 95% interval spanning zero. Offsetting the point-estimate night variable contribution loss would require +0.134 daytime orders per assigned user. The forecast backtest chose the last-week baseline with 24.8 city-week orders of mean absolute error. The Ask the Data interface matches approved questions to stored, verified SQL results and asks for clarification when intent is unclear.

## Final mandatory analysis update

The experiment now checks assignment uniqueness, city balance, pre-launch order frequency and actual fee treatment. Free delivery raised night frequency by 0.0966 orders per assigned user with a 95% interval of 0.0670 to 0.1262. The AOV difference was about ₹0.99 per night order with a customer bootstrap interval spanning zero. Variable contribution fell by ₹12.73 per assigned user. The treatment effect on frequency was smaller in weeks 5–8 than weeks 1–4, with a late-minus-early difference of −0.0477 and a 95% interval from −0.0637 to −0.0317.

The cost build now reads goods margin, packaging and night store costs directly from `cost_sheet.json`. The 24 city-hour-band rows include zero-order store-night costs and reconcile with the overall night margin. A single final PDF assembles the CFO memo, data audit, metric definitions, unit economics, all 12 answers and SQL, experiment and optional analyses.

For each decision, record the date, question, hypothesis, source query, result, interpretation, assumptions, limitations and next action. Link the validation entry and commit.
