"""Regression checks for optional profile criteria.

Run with: python -m unittest discover -s tests
"""
import unittest
import pandas as pd

from app import classification, match_samples


class ProfileTests(unittest.TestCase):
    def test_collapsed_probabilities(self):
        expected = {
            "Very low probability": "S",
            "Low probability": "S",
            "S": "S",
            "Moderate probability": "M",
            "High probability": "R",
            "Very high probability": "R",
            "R": "R",
        }
        for raw, target in expected.items():
            with self.subTest(raw=raw):
                self.assertEqual(classification(raw), target)

    def test_unknown_is_not_susceptible(self):
        self.assertIsNone(classification(None))
        self.assertIsNone(classification("Unknown"))

    def test_unselected_drugs_are_unconstrained(self):
        frame = pd.DataFrame({
            "Sample": ["A", "B", "C", "D"],
            "rifampicin_DrugConclusion": ["R", "High probability", "S", None],
            "bedaquiline_DrugConclusion": ["S", "High probability", "S", "S"],
        })
        self.assertEqual(len(match_samples(frame, {})), 4)
        self.assertEqual(len(match_samples(frame, {"rifampicin": "Any"})), 4)
        self.assertEqual(
            match_samples(frame, {"rifampicin": "R", "bedaquiline": "S"})["Sample"].tolist(),
            ["A"],
        )
        self.assertEqual(
            match_samples(frame, {"rifampicin": "S"})["Sample"].tolist(), ["C"]
        )
        self.assertTrue(match_samples(frame, {"missing_drug": "R"}).empty)


if __name__ == "__main__":
    unittest.main()
