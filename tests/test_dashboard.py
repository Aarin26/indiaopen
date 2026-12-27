"""Check representative dashboard selections against the SQL source."""
import unittest
from pathlib import Path
import re

import duckdb
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]


class DashboardChecks(unittest.TestCase):
    def test_filtered_order_count(self):
        app = AppTest.from_file(str(ROOT / "dashboard/app.py")).run(timeout=90)
        self.assertFalse(app.exception)
        app.sidebar.selectbox[0].set_value("Mumbai").run(timeout=90)
        app.sidebar.selectbox[1].set_value("Night").run(timeout=90)
        app.sidebar.selectbox[2].set_value("Control").run(timeout=90)
        app.sidebar.slider[0].set_value((1, 4)).run(timeout=90)
        self.assertFalse(app.exception)
        observed = int(re.sub(r"\D", "", app.metric[0].value))
        con = duckdb.connect(str(ROOT / "data/work/night_owl.duckdb"), read_only=True)
        expected = con.execute("""
            SELECT count(*) FROM clean_orders
            WHERE city='Mumbai' AND hour_band='night'
              AND experiment_group='control'
              AND placed_ist>=TIMESTAMP '2026-09-28'
              AND placed_ist<TIMESTAMP '2026-10-26'
        """).fetchone()[0]
        con.close()
        self.assertEqual(observed, expected)

    def test_all_open_simulator_and_question_chat(self):
        app = AppTest.from_file(str(ROOT / "dashboard/app.py")).run(timeout=90)
        self.assertFalse(app.exception)
        app.radio[0].set_value("All stores open").run(timeout=90)
        self.assertFalse(app.exception)
        self.assertEqual(app.metric[6].value, "₹0")
        app.chat_input[0].set_value("net GMV by city").run(timeout=90)
        self.assertFalse(app.exception)
        self.assertEqual(len(app.chat_message), 2)


if __name__ == "__main__":
    unittest.main()
