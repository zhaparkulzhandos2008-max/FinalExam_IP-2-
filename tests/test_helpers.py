"""
test_helpers.py – unit tests for utils/helpers.py
Run with: python -m unittest discover  OR  pytest tests/
"""

import json
import os
import sys
import tempfile
import unittest

# Make sure project root is on the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import utils.helpers as helpers


class TestLoadScores(unittest.TestCase):

    def test_returns_default_when_file_missing(self):
        """load_scores() must return default structure if JSON file does not exist."""
        original = helpers.SCORES_PATH
        helpers.SCORES_PATH = "/tmp/nonexistent_scores_xyz.json"
        try:
            data = helpers.load_scores()
            self.assertEqual(data["high_score"], 0)
            self.assertEqual(data["history"], [])
        finally:
            helpers.SCORES_PATH = original

    def test_returns_default_on_corrupt_json(self):
        """load_scores() must handle corrupt JSON gracefully."""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            f.write("NOT VALID JSON {{{{")
            tmp_path = f.name
        original = helpers.SCORES_PATH
        helpers.SCORES_PATH = tmp_path
        try:
            data = helpers.load_scores()
            self.assertEqual(data["high_score"], 0)
        finally:
            helpers.SCORES_PATH = original
            os.unlink(tmp_path)

    def test_loads_existing_data(self):
        """load_scores() must correctly read an existing JSON file."""
        sample = {"high_score": 42, "history": [10, 20, 42]}
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump(sample, f)
            tmp_path = f.name
        original = helpers.SCORES_PATH
        helpers.SCORES_PATH = tmp_path
        try:
            data = helpers.load_scores()
            self.assertEqual(data["high_score"], 42)
            self.assertIn(42, data["history"])
        finally:
            helpers.SCORES_PATH = original
            os.unlink(tmp_path)


class TestSaveScore(unittest.TestCase):

    def setUp(self):
        self._tmp = tempfile.NamedTemporaryFile(suffix=".json", delete=False)
        self._tmp.close()
        self._original = helpers.SCORES_PATH
        helpers.SCORES_PATH = self._tmp.name

    def tearDown(self):
        helpers.SCORES_PATH = self._original
        if os.path.exists(self._tmp.name):
            os.unlink(self._tmp.name)

    def test_saves_score_to_history(self):
        """save_score() must append the score to history."""
        helpers.save_score(15)
        data = helpers.load_scores()
        self.assertIn(15, data["history"])

    def test_updates_high_score(self):
        """save_score() must update high_score when new score is greater."""
        helpers.save_score(10)
        helpers.save_score(99)
        data = helpers.load_scores()
        self.assertEqual(data["high_score"], 99)

    def test_high_score_not_lowered(self):
        """save_score() must NOT lower high_score when new score is smaller."""
        helpers.save_score(50)
        helpers.save_score(5)
        data = helpers.load_scores()
        self.assertEqual(data["high_score"], 50)

    def test_invalid_score_raises(self):
        """save_score() must raise ValueError for negative or non-integer input."""
        with self.assertRaises(ValueError):
            helpers.save_score(-1)
        with self.assertRaises((ValueError, TypeError)):
            helpers.save_score("abc")  # type: ignore


class TestGetHighScore(unittest.TestCase):

    def test_returns_zero_when_no_scores(self):
        """get_high_score() returns 0 if no scores have been saved."""
        original = helpers.SCORES_PATH
        helpers.SCORES_PATH = "/tmp/nonexistent_hs_xyz.json"
        try:
            self.assertEqual(helpers.get_high_score(), 0)
        finally:
            helpers.SCORES_PATH = original


if __name__ == "__main__":
    unittest.main()
