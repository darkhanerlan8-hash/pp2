# TSIS 4 — Snake with PostgreSQL

Run: `pip install pygame psycopg2-binary`, create `snake_db` (see `schema.sql`), set the password in `config.py`, then `python main.py`.

- **Leaderboard:** username typed on the main menu; result (username, score, level, time) saved after game over; Top 10 screen; personal best shown during play
- **Poison food** (dark red with an X): snake loses 2 segments; length ≤ 1 → game over
- **Power-ups** (one on the field, disappears after 8 s): Speed boost 5 s, Slow motion 5 s, Shield (ignores the next wall / self / obstacle hit)
- **Obstacles** from level 3, placed randomly; a flood-fill check guarantees the snake is not trapped; food and power-ups never spawn on them
- **settings.json:** snake colour, grid on/off, sound on/off (Settings screen → Save & Back)
- **Screens:** Main Menu, Game Over, Leaderboard, Settings
