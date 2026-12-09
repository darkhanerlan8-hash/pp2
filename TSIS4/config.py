"""Game constants and database connection settings."""
import os

# --- window / grid
CELL = 20
COLS, ROWS = 30, 24
HUD_H = 44
WIDTH, HEIGHT = COLS * CELL, ROWS * CELL + HUD_H
FPS = 60

# --- gameplay
START_SPEED = 7            # moves per second at level 1
SPEED_PER_LEVEL = 1.5
FOOD_PER_LEVEL = 4         # level up every N food items
OBSTACLE_START_LEVEL = 3
POWERUP_FIELD_TIME = 8000  # ms on the field before it disappears
POWERUP_EFFECT_TIME = 5000 # ms for speed boost / slow motion
FOOD_TIMER = 6000          # ms before a "timed" food disappears

# --- colours
BG = (18, 20, 26)
PANEL = (36, 40, 52)
GRID = (32, 36, 46)
WHITE = (240, 240, 240)
GREY = (150, 155, 165)
ACCENT = (80, 200, 120)
RED = (220, 60, 60)
POISON = (110, 0, 20)
WALL = (120, 120, 135)

SNAKE_COLORS = [
    [60, 200, 90], [70, 140, 240], [240, 200, 50], [230, 90, 200], [240, 240, 240], [255, 130, 40],
]

# --- PostgreSQL (change here or set environment variables)
DB_CONFIG = {
    "host": os.getenv("SNAKE_DB_HOST", "localhost"),
    "port": int(os.getenv("SNAKE_DB_PORT", "5432")),
    "dbname": os.getenv("SNAKE_DB_NAME", "snake_db"),
    "user": os.getenv("SNAKE_DB_USER", "postgres"),
    "password": os.getenv("SNAKE_DB_PASSWORD", "postgres"),
}
