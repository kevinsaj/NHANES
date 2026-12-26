import unittest
import numpy as np
import pandas as pd
from upf_hscrp.core import aggregate_energy, prepare_analysis, summarize_groups, adjusted_logistic


class CoreTests(unittest.TestCase):
    def setUp(self):
        self.foods = pd.DataFrame({"participant_id": ["a", "a", "b", "b", "c"],
                                   "energy_kcal": [80, 20, 40, 60, 100],
                                   "nova_group": [1, 4, 1, 4, 4]})
        self.people = pd.DataFrame({"participant_id": ["a", "b", "c"], "age_years": [30, 40, 50],
                                    "hscrp_mg_l": [2.9, 3.0, 8.0], "current_smoker": [0, 1, 0],
                                    "inactive": [1, 0, 1]})

    def test_energy_and_boundaries(self):
        result = prepare_analysis(self.foods, self.people)
        self.assertEqual(result.upf_percent.tolist(), [20, 60, 100])
        self.assertEqual(result.upf_band.tolist(), ["20-<40", "60-<80", "80-100"])
        self.assertEqual(result.elevated_hscrp.tolist(), [0, 1, 1])
        self.assertEqual(summarize_groups(result).n.sum(), 3)

    def test_reject_invalid_nova(self):
        self.foods.loc[0, "nova_group"] = 9
        with self.assertRaisesRegex(ValueError, "NOVA"):
            aggregate_energy(self.foods)

    def test_reject_zero_energy(self):
        self.foods.loc[self.foods.participant_id == "a", "energy_kcal"] = 0
        with self.assertRaisesRegex(ValueError, "positive total"):
            aggregate_energy(self.foods)

    def test_reject_missing_link(self):
        with self.assertRaisesRegex(ValueError, "IDs differ"):
            prepare_analysis(self.foods, self.people.iloc[:2])

    def test_fit_valid(self):
        rng = np.random.default_rng(134)
        n = 800
        band = rng.choice(["0-<20", "20-<40", "40-<60"], size=n)
        age = rng.integers(18, 81, n)
        smoker = rng.binomial(1, 0.3, n)
        inactive = rng.binomial(1, 0.4, n)
        probability = 1 / (1 + np.exp(-(-2 + 0.9 * (band == "40-<60") + 0.02 * age + 0.5 * smoker)))
        frame = pd.DataFrame({"upf_band": band, "age_years": age, "current_smoker": smoker,
                              "inactive": inactive, "elevated_hscrp": rng.binomial(1, probability)})
        result = adjusted_logistic(frame).set_index("term")
        self.assertGreater(result.loc["upf_band:40-<60", "odds_ratio"], 1)
        self.assertTrue((result.ci95_lower < result.odds_ratio).all())
        self.assertTrue((result.odds_ratio < result.ci95_upper).all())


if __name__ == "__main__":
    unittest.main()
