import math
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

from summarize import HERE, RULES, chart, concentration, rank_weights, read_returns


class PortfolioTests(unittest.TestCase):
    def test_rank_order_and_normalization(self):
        for n in (1, 3, 12, 100):
            for rule in RULES:
                weights = rank_weights(rule, n)
                self.assertEqual(len(weights), n)
                self.assertEqual(weights, sorted(weights, reverse=True))
                self.assertAlmostEqual(math.fsum(weights), 1)

    def test_concentration(self):
        expected = {
            "Equal": (3 / 12, 12),
            "Linear": (33 / 78, 78**2 / 650),
            "Geometric": (3584 / 4095, 3 * 4095 / 4097),
        }
        for name, (share, count) in expected.items():
            weights = rank_weights(name)
            actual_share, actual_count = concentration(weights[::-1])
            self.assertAlmostEqual(actual_share, share)
            self.assertAlmostEqual(actual_count, count)

    def test_invalid_weights(self):
        for weights in ([], [1.2, -0.2], [0.2, 0.1], [float("nan")]):
            with self.assertRaises(ValueError):
                concentration(weights)

    def test_repeated_rule(self):
        with TemporaryDirectory() as directory:
            sample = Path(directory) / "duplicate.csv"
            data = (HERE / "validation.csv").read_text(encoding="utf-8")
            sample.write_text(data + data.splitlines()[1] + "\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_returns(sample)

    def test_chart_matches_data(self):
        returns = read_returns(HERE / "validation.csv")
        source = chart(returns)
        ElementTree.fromstring(source)
        self.assertEqual(source, (HERE / "weighting.svg").read_text(encoding="utf-8"))
        for pair in returns.values():
            for value in pair:
                self.assertIn(f"{value:.2f}%".replace("-", "−"), source)


if __name__ == "__main__":
    unittest.main()
