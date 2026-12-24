import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from clean_data import clean, normalize_column  # noqa: E402


class CleanDataTests(unittest.TestCase):
    def test_normalize_column(self):
        self.assertEqual(normalize_column(" Reading Date "), "reading_date")
        self.assertEqual(normalize_column("Usage (kWh)"), "usage_kwh")

    def test_dedupes_and_standardizes(self):
        df = pd.DataFrame(
            {
                "Meter ID": ["M-1", "M-1", "M-2"],
                "Reading Date": ["2026-11-01", "2026-11-01", "11/02/2026"],
                "Usage": ["100", "100", "N/A"],
                "Usage Unit": ["kWh", "kWh", "kWh"],
            }
        )
        cleaned, report = clean(df)
        self.assertEqual(report["rows_in"], 3)
        self.assertEqual(report["rows_out"], 2)
        self.assertIn("quality_flags", cleaned.columns)

    def test_mwh_converted_to_kwh(self):
        df = pd.DataFrame(
            {
                "Meter ID": ["M-1"],
                "Reading Date": ["2026-11-01"],
                "Usage": ["0.5"],
                "Usage Unit": ["MWh"],
            }
        )
        cleaned, _ = clean(df)
        self.assertEqual(float(cleaned.loc[0, "usage"]), 500.0)
        self.assertEqual(cleaned.loc[0, "usage_unit"], "kWh")


if __name__ == "__main__":
    unittest.main()
