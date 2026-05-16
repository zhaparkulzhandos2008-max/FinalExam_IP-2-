"""
helpers.py – utility functions for score persistence.
"""

import json
import os

SCORES_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "scores.json")


def _default_data():
    return {"high_score": 0, "history": []}


def load_scores() -> dict:
    """Load scores from JSON file. Returns default structure if file is missing or corrupt."""
    try:
        with open(SCORES_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        if "high_score" not in data or "history" not in data:
            return _default_data()
        return data
    except (FileNotFoundError, json.JSONDecodeError):
        return _default_data()


def save_score(score: int) -> dict:
    """
    Save a new score to the JSON file.
    Updates high_score if the new score is greater.
    Returns the updated scores dict.
    """
    if not isinstance(score, int) or score < 0:
        raise ValueError("Score must be a non-negative integer.")

    data = load_scores()
    data["history"].append(score)
    if score > data["high_score"]:
        data["high_score"] = score

    os.makedirs(os.path.dirname(SCORES_PATH), exist_ok=True)
    with open(SCORES_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    return data


def get_high_score() -> int:
    """Return the current high score."""
    return load_scores()["high_score"]
