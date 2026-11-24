# TSIS 2 — Paint Application, Extended Drawing Tools

Run: `pip install pygame` then `python paint.py`

## Features

| Source | Feature |
|---|---|
| Practice 10 | Rectangle, circle, eraser, colour picker (palette) |
| Practice 11 | Square, right triangle, equilateral triangle, rhombus |
| TSIS 2 · 3.1 | **Pencil** (freehand, `pygame.draw.line` between mouse positions) and **straight line** with live preview |
| TSIS 2 · 3.2 | **Brush size** small 2 px / medium 5 px / large 10 px — keys `1` `2` `3` or toolbar buttons; applies to every tool and shape |
| TSIS 2 · 3.3 | **Flood fill** with `get_at()` / `set_at()`, stops at any different colour (exact match) |
| TSIS 2 · 3.4 | **Ctrl+S** saves `canvas_YYYYMMDD_HHMMSS_mmm.png` via `pygame.image.save` + `datetime` |
| TSIS 2 · 3.5 | **Text tool** — click to place, type, `Enter` to confirm, `Esc` to cancel (`pygame.font.SysFont`) |

## Keyboard shortcuts

| Key | Tool | Key | Tool |
|---|---|---|---|
| P | Pencil | T | Right triangle |
| L | Line | Y | Equilateral triangle |
| R | Rectangle | H | Rhombus |
| C | Circle | E | Eraser |
| Q | Square | F | Fill |
| X | Text | 1 / 2 / 3 | Brush size |
| Ctrl+S | Save PNG | Ctrl+N | Clear canvas |

## Files

- `paint.py` — the app: toolbar, event loop, previews, text tool
- `tools.py` — shape drawing, flood fill, timestamped save
- `assets/` — reserved for icons or fonts (none needed)
