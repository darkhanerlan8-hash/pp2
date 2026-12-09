# TSIS 3 — Racer

Run: `pip install pygame` then `python main.py`

- **Hazards:** oil (car slides), potholes and barriers (crash), speed bumps (slow down)
- **Road events:** moving barriers, speed bumps, nitro boost strips
- **Traffic:** cars move down; a collision ends the run; nothing spawns on top of the player; more traffic and obstacles as distance grows
- **Power-ups (one active at a time, uncollected ones disappear after 6 s):** Nitro (4 s boost), Shield (blocks one crash), Repair (instantly removes the nearest obstacle and any slow-down)
- **Score** = coins × 10 + distance / 10 + power-up and finish bonuses; distance and metres left are shown with a progress bar
- **Leaderboard:** top 10 saved in `leaderboard.json`; name entered before each game
- **Settings** (`settings.json`, loaded at start, saved immediately): sound, car colour, difficulty
