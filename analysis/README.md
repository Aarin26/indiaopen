# Python analysis

Use the shared SQL results for experiment inference, schedule testing and bonus analysis. Record the random seed, sample definition, assumptions and validation method for each run. Keep the schedule holdout separate from optimization.

Run `schedule.py` after `scripts/build.py`. It solves a binary store-weekday schedule using weeks 1–4 with a minimum order retention constraint, exports the rules, and replays weeks 5–8. The dashboard permits manual edits to the 16 × 7 grid and a hypothetical daytime shift share.

Run `bonus.py` to generate the assigned-user daytime comparison, city demand forecast, dashboard extracts and written reports. The forecast selects between last-week demand and a four-week moving average using rolling backtests on weeks 5–8. `ask_data.py` matches questions to the 12 published SQL results in `answers.json`. It does not issue arbitrary queries.
