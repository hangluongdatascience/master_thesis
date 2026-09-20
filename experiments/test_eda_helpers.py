"""Read-only regression checks: python -m unittest discover -s experiments -p test_eda_helpers.py."""

import unittest

import numpy as np
import pandas as pd

from src.analysis.full_eda import sum_observed, waiting_column
from src.visualization.chart_style import COLORS, vn_number


class EDAHelpersTests(unittest.TestCase):
    def test_all_missing_time_is_not_zero(self):
        frame = pd.DataFrame({"a": [np.nan, 2., 0.], "b": [np.nan, np.nan, 0.]})
        result = sum_observed(frame)
        self.assertTrue(np.isnan(result.iloc[0]))
        self.assertEqual(result.iloc[1], 2.)
        self.assertEqual(result.iloc[2], 0.)

    def test_short_route_mapping_is_explicit(self):
        self.assertEqual(waiting_column(2, 3, "pipeline"), "avg_waiting_time_soc2")
        self.assertEqual(waiting_column(2, 3, "named_slots"), "avg_waiting_time_lm")
        self.assertEqual(waiting_column(1, 3, "named_slots"), "avg_waiting_time_soc1")

    def test_long_route_mappings_agree(self):
        for pos in range(5):
            self.assertEqual(waiting_column(pos, 5, "pipeline"), waiting_column(pos, 5, "named_slots"))

    def test_unknown_mapping_rejected(self):
        with self.assertRaises(ValueError):
            waiting_column(0, 3, "unknown")

    def test_vietnamese_number_format(self):
        self.assertEqual(vn_number(12345.67, 2), "12.345,67")
        self.assertEqual(vn_number(-16.56, 2), "-16,56")
        self.assertEqual(vn_number(np.nan), "—")

    def test_palette_matches_project_definition(self):
        self.assertEqual(COLORS["primary"], "#163E64")
        self.assertEqual(COLORS["secondary"], "#2F6F9F")
        self.assertEqual(COLORS["danger"], "#C94C4C")


if __name__ == "__main__":
    unittest.main()
