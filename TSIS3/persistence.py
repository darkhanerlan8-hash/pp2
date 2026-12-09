"""Saving and loading settings.json and leaderboard.json."""
import json
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SETTINGS_FILE = os.path.join(BASE_DIR, "settings.json")
LEADERBOARD_FILE = os.path.join(BASE_DIR, "leaderboard.json")

DEFAULT_SETTINGS = {
    "sound": True,
    "car_color": "red",
    "difficulty": "normal",
    "last_username": "",
}

CAR_COLORS = {
    "red": (220, 40, 40),
    "blue": (40, 110, 230),
    "green": (40, 180, 80),
    "yellow": (235, 200, 40),
    "purple": (150, 70, 200),
}

DIFFICULTIES = ["easy", "normal", "hard"]


def _read_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def _write_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def load_settings():
    data = _read_json(SETTINGS_FILE, {})
    settings = dict(DEFAULT_SETTINGS)
    settings.update({k: v for k, v in data.items() if k in DEFAULT_SETTINGS})
    if settings["car_color"] not in CAR_COLORS:
        settings["car_color"] = DEFAULT_SETTINGS["car_color"]
    if settings["difficulty"] not in DIFFICULTIES:
        settings["difficulty"] = DEFAULT_SETTINGS["difficulty"]
    return settings


def save_settings(settings):
    _write_json(SETTINGS_FILE, settings)


def load_leaderboard():
    data = _read_json(LEADERBOARD_FILE, [])
    if not isinstance(data, list):
        return []
    return sorted(data, key=lambda e: e.get("score", 0), reverse=True)[:10]


def add_score(name, score, distance, coins):
    """Add a result and keep only the top 10. Returns the player's rank (1-10) or None."""
    board = _read_json(LEADERBOARD_FILE, [])
    if not isinstance(board, list):
        board = []
    entry = {
        "name": name,
        "score": int(score),
        "distance": int(distance),
        "coins": int(coins),
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }
    board.append(entry)
    board.sort(key=lambda e: e.get("score", 0), reverse=True)
    board = board[:10]
    _write_json(LEADERBOARD_FILE, board)
    return board.index(entry) + 1 if entry in board else None
