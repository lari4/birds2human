import json
import unittest
from pathlib import Path

from experiments.h03_alarm import run


class AlarmTests(unittest.TestCase):
    def test_reference(self):
        path = Path(run.__file__).with_name("reference.json")
        self.assertEqual(run.report(), json.loads(path.read_text(encoding="utf-8")))

    def test_study_totals(self):
        train, test = run.load()
        self.assertEqual(len(train), 7)
        self.assertEqual(tuple(map(sum, zip(*train.values()))), (25, 84))
        self.assertEqual(tuple(map(sum, zip(*test.values()))), (22, 93))

    def test_brier_weights_trials(self):
        self.assertEqual(run.brier({"a": 0, "b": 1}, {"a": (1, 1), "b": (9, 9)}), 0.1)
        with self.assertRaises(ValueError):
            run.brier({}, {"a": (1, 1)})

    def test_external_calculation(self):
        train, test = run.load()
        self.assertAlmostEqual(run.brier(run.additive(train), test), 0.11972583192244346)
        self.assertAlmostEqual(run.brier(run.pooled(train, (0, 1), 0), test), 0.12388, 5)
