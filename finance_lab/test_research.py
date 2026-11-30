import unittest

from finance_lab.history import clean, sessions
from finance_lab.research import INITIAL, track


class HistoryTests(unittest.TestCase):
    def test_calendar_count_and_holiday_exclusion(self):
        expected = sessions()
        self.assertEqual(len(expected), 243)
        self.assertNotIn("2024-02-09", expected)
        self.assertIn("2024-02-19", expected)

    def test_reject_missing_duplicate_and_invalid_rows(self):
        rows = [(day, "100") for day in sorted(sessions())]
        self.assertEqual(len(clean(rows)), 243)
        variants = [rows[1:], rows + rows[:1], [*rows[1:], (rows[0][0], "NaN")]]
        for variant in variants:
            with self.assertRaises(ValueError):
                clean(variant)


class PortfolioTests(unittest.TestCase):
    def test_hold_and_rebalance_with_cost_and_same_close_valuation(self):
        days = ["2023-12-29", "2024-01-02", "2024-02-01", "2024-02-02"]
        series = [{"prices": list(zip(days, prices))}
                  for prices in ([100, 100, 200, 100], [100, 100, 100, 100])]
        self.assertEqual(track(series), [INITIAL, INITIAL, 300_000, INITIAL])
        result = track(series, rebalance=True)
        self.assertEqual(result, [INITIAL, INITIAL, 300_000, 225_000])
        self.assertAlmostEqual(track(series, cost=0.01, rebalance=True)[-1], 224_250)


if __name__ == "__main__":
    unittest.main()
