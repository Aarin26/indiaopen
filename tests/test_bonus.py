"""Regression checks for the optional analytical features."""
import unittest
from pathlib import Path
import sys

import duckdb
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from analysis.ask_data import find_answer, load_answers, respond
from analysis.schedule import optimize_schedule, prepare_nights, replay, summary


class BonusChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.nights = prepare_nights(pd.read_parquet(ROOT / "data/dashboard/schedule_nights.parquet"))

    def test_schedule_training_target_and_all_open_baseline(self):
        rules = optimize_schedule(self.nights)
        evaluated = replay(self.nights, rules)
        training = summary(evaluated).iloc[0]
        self.assertGreaterEqual(training["Retained share"], 0.90)
        all_open = replay(self.nights, rules.assign(open=True))
        self.assertTrue(np.isclose(
            all_open.simulated_contribution_inr.sum(),
            self.nights.contribution_inr.sum(),
        ))

    def test_shift_assumption_changes_only_closed_nights(self):
        rules = optimize_schedule(self.nights)
        baseline = replay(self.nights, rules)
        shifted = replay(self.nights, rules, 0.5, 100)
        expected = baseline.loc[~baseline.open, "orders"].sum() * 50
        self.assertAlmostEqual(
            shifted.simulated_contribution_inr.sum()
            - baseline.simulated_contribution_inr.sum(),
            expected,
        )

    def test_all_official_questions_match_and_unsupported_is_safe(self):
        answers = load_answers()
        self.assertEqual(len(answers), 12)
        for item in answers:
            self.assertEqual(find_answer(item["question"], answers)["number"], item["number"])
        answer, number = respond("question 2", answers)
        self.assertEqual(number, 2)
        self.assertIn("SELECT", answer)
        followup, number = respond("and Mumbai?", answers, number)
        self.assertEqual(number, 2)
        self.assertIn("Mumbai", followup)
        unsupported, number = respond("weather tomorrow", answers)
        self.assertIsNone(number)
        self.assertIn("more specific", unsupported)

    def test_forecast_files_cover_four_cities_and_four_future_weeks(self):
        forecast = pd.read_parquet(ROOT / "data/dashboard/night_forecast.parquet")
        backtest = pd.read_parquet(ROOT / "data/dashboard/night_forecast_backtest.parquet")
        self.assertEqual(len(forecast), 16)
        self.assertEqual(set(forecast.week), {9, 10, 11, 12})
        self.assertEqual(set(backtest.week), {5, 6, 7, 8})
        self.assertTrue((forecast.low_sensitivity <= forecast.forecast_orders).all())
        self.assertTrue((forecast.forecast_orders <= forecast.high_sensitivity).all())


if __name__ == "__main__":
    unittest.main()
