"""Checks on the cleaned table and on the bridge.

Run with: python3 -m unittest -v test_bridge
"""
import csv
import json
import math
import os
import subprocess
import sys
import unittest

import bridge

HERE = os.path.dirname(os.path.abspath(__file__))


class CleanTable(unittest.TestCase):
    def test_original_values_still_match_the_raw_responses(self):
        """The 585 value comparisons from check_values.py, run separately."""
        out = subprocess.run([sys.executable, os.path.join(HERE, "check_values.py")],
                             capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn("checked 585 values", out.stdout)
        self.assertIn("no mismatches", out.stdout)

    def test_coverage_and_missing_cells(self):
        index = bridge.load_csv()
        self.assertTrue(bridge.check_coverage(index))
        for country in ("BGD", "IND"):
            for year in (1987, 1988, 1989):
                self.assertEqual(index[(country, year)]["gdp_pc_ppp_intl_usd"], "")
            self.assertNotEqual(index[(country, 1990)]["gdp_pc_ppp_intl_usd"], "")

    def test_duplicate_rows_are_rejected(self):
        path = os.path.join(HERE, "data", "south_asia_gdp_per_capita.csv")
        with open(path, encoding="utf-8") as fh:
            rows = list(csv.reader(fh))
        doubled = os.path.join(HERE, "outputs", "_duplicate_check.csv")
        os.makedirs(os.path.dirname(doubled), exist_ok=True)
        with open(doubled, "w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh)
            writer.writerow(rows[0])
            writer.writerows(rows[1:])
            writer.writerow(rows[1])
        try:
            with self.assertRaises(ValueError):
                bridge.load_csv(doubled)
        finally:
            os.remove(doubled)

    def test_nonpositive_levels_are_rejected(self):
        index = bridge.load_csv()
        index[("BGD", 2020)]["gdp_pc_current_usd"] = "-1"
        with self.assertRaises(ValueError):
            bridge.level(index, "BGD", 2020, "gdp_pc_current_usd")


class Crossing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = bridge.build(bridge.load_csv())
        cls.series = {row["year"]: row for row in cls.result["series"]}

    def test_only_the_current_dollar_series_crosses(self):
        ahead = [year for year, row in self.series.items() if row["nominal"] > 1]
        self.assertEqual(ahead, [2019, 2020, 2021, 2022, 2023, 2024])
        self.assertEqual([y for y, r in self.series.items() if r["volume"] > 1], [])
        self.assertEqual([y for y, r in self.series.items() if r["ppp"] and r["ppp"] > 1], [])

    def test_2024_gap_is_inside_the_rounding_of_the_headline(self):
        self.assertAlmostEqual(self.series[2024]["gap_usd"], 2.14, places=2)
        self.assertTrue(self.series[2024]["fragile_10bp"])

    def test_annual_catch_up_and_opposite_direction_counts(self):
        changes = [row for year, row in self.series.items() if year > 1987]
        self.assertEqual(sum(1 for row in changes if row["catchup"]), 16)
        self.assertEqual(sum(1 for row in changes if row["opposite_sign"]), 15)

    def test_2020_bridge_from_unrounded_inputs(self):
        row = self.series[2020]
        self.assertAlmostEqual(row["nominal_logpoints"], 12.2488, places=3)
        self.assertAlmostEqual(row["volume_logpoints"], 9.4784, places=3)
        self.assertAlmostEqual(row["residual_logpoints"], 2.7704, places=3)
        self.assertAlmostEqual(row["volume_logpoints"] + row["residual_logpoints"],
                               row["nominal_logpoints"], places=10)

    def test_2023_residual_is_the_conversion(self):
        row = self.series[2023]
        self.assertLess(row["residual_logpoints"], -10)
        self.assertLess(abs(row["volume_logpoints"]), 2)

    def test_residual_split_adds_up_and_matches_the_published_rate(self):
        split = {row["year"]: row for row in self.result["split"]}
        row = split[2020]
        self.assertAlmostEqual(row["volume_logpoints"], 9.4784, places=3)
        self.assertAlmostEqual(row["deflator_logpoints"], -0.9334, places=3)
        self.assertAlmostEqual(row["conversion_logpoints"], 3.7038, places=3)
        self.assertAlmostEqual(row["check_sum_logpoints"], row["nominal_logpoints"], places=9)
        for year in (2020, 2023):
            for country, key in (("BGD", "implied_conversion_bgd"), ("IND", "implied_conversion_ind")):
                self.assertAlmostEqual(split[year][key], split[year]["atls_" + country.lower()],
                                       places=6)

    def test_timing_sensitivity_runs_one_way(self):
        gaps = [row["gap_usd"] for row in self.result["timing"]]
        self.assertEqual(gaps, sorted(gaps, reverse=True))
        self.assertAlmostEqual(gaps[0], 341.81, places=2)
        self.assertAlmostEqual(gaps[3], 241.02, places=2)

    def test_2030_tie_hurdle(self):
        ratio = self.series[2025]["nominal"]
        hurdle = 100 * (ratio ** (-1 / 5) - 1)
        self.assertAlmostEqual(hurdle, 0.5556, places=3)

    def test_sri_lanka_reverses_sign_in_2023(self):
        control = {row["year"]: row for row in self.result["sri_lanka"]}
        self.assertTrue(control[2023]["sign_reversal"])
        self.assertGreater(control[2023]["current_usd_pct"], 10)
        self.assertLess(control[2023]["constant_2015_usd_pct"], 0)


if __name__ == "__main__":
    unittest.main()
