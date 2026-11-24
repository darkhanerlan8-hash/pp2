# Music Player

Keyboard-controlled music player built on `pygame.mixer`.

| Key | Action |
|---|---|
| P | Play |
| S | Stop |
| N | Next track |
| B | Previous track (Back) |
| Q / Esc | Quit |

- Every `.wav`, `.mp3` and `.ogg` file in `music/` is loaded into the playlist (sorted by name).
- The window shows the current track, its number in the playlist, and a progress bar with time.
- When a track ends, the next one starts automatically.

Three sample tracks are included; drop your own files into `music/` to use them.

Run: `python main.py`
