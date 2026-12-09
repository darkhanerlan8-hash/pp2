"""TSIS 4 - Snake with PostgreSQL leaderboard. Run:  python main.py"""
import json
import os
import sys

import pygame

import db
from config import WIDTH, HEIGHT, FPS, BG, PANEL, WHITE, GREY, ACCENT, RED, SNAKE_COLORS
from game import SnakeGame

SETTINGS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.json")
DEFAULT_SETTINGS = {"snake_color": [60, 200, 90], "grid": True, "sound": True}


# ------------------------------------------------------------ settings.json
def load_settings():
    settings = dict(DEFAULT_SETTINGS)
    try:
        with open(SETTINGS_FILE, encoding="utf-8") as f:
            data = json.load(f)
        settings.update({k: v for k, v in data.items() if k in DEFAULT_SETTINGS})
    except (FileNotFoundError, json.JSONDecodeError):
        pass
    return settings


def save_settings(settings):
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, indent=2)


# ------------------------------------------------------------ UI helpers
def text(surface, s, size, color, center=None, topleft=None, bold=True):
    img = pygame.font.SysFont("arial", size, bold=bold).render(str(s), True, color)
    r = img.get_rect()
    if center:
        r.center = center
    else:
        r.topleft = topleft
    surface.blit(img, r)


class Button:
    def __init__(self, label, center, w=240, h=46):
        self.label = label
        self.rect = pygame.Rect(0, 0, w, h)
        self.rect.center = center

    def draw(self, s):
        hover = self.rect.collidepoint(pygame.mouse.get_pos())
        pygame.draw.rect(s, ACCENT if hover else PANEL, self.rect, border_radius=8)
        pygame.draw.rect(s, ACCENT, self.rect, 2, border_radius=8)
        text(s, self.label, 22, (15, 15, 15) if hover else WHITE, center=self.rect.center)

    def clicked(self, e):
        return e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and self.rect.collidepoint(e.pos)


def quit_game():
    pygame.quit()
    sys.exit()


# ------------------------------------------------------------ screens
def main_menu(screen, clock, username):
    """Main menu with username entry. Returns (action, username)."""
    buttons = {
        "play": Button("Play", (WIDTH // 2, 280)),
        "leaderboard": Button("Leaderboard", (WIDTH // 2, 336)),
        "settings": Button("Settings", (WIDTH // 2, 392)),
        "quit": Button("Quit", (WIDTH // 2, 448)),
    }
    warning = ""
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                return "quit", username
            if e.type == pygame.KEYDOWN:
                if e.key == pygame.K_BACKSPACE:
                    username = username[:-1]
                elif e.key == pygame.K_RETURN:
                    if username.strip():
                        return "play", username.strip()
                    warning = "Type your name first"
                elif e.unicode and e.unicode.isprintable() and len(username) < 20:
                    username += e.unicode
            for name, b in buttons.items():
                if b.clicked(e):
                    if name == "play" and not username.strip():
                        warning = "Type your name first"
                    else:
                        return name, username.strip()
        screen.fill(BG)
        text(screen, "SNAKE", 60, ACCENT, center=(WIDTH // 2, 70))
        text(screen, "Username:", 20, GREY, center=(WIDTH // 2, 140), bold=False)
        box = pygame.Rect(0, 0, 300, 44)
        box.center = (WIDTH // 2, 180)
        pygame.draw.rect(screen, PANEL, box, border_radius=8)
        pygame.draw.rect(screen, ACCENT, box, 2, border_radius=8)
        cursor = "|" if (pygame.time.get_ticks() // 500) % 2 == 0 else ""
        text(screen, username + cursor, 24, WHITE, center=box.center)
        if warning:
            text(screen, warning, 18, RED, center=(WIDTH // 2, 226))
        for b in buttons.values():
            b.draw(screen)
        if not db.available:
            text(screen, "Database not connected - results will not be saved", 16, RED,
                 center=(WIDTH // 2, HEIGHT - 40), bold=False)
            text(screen, db.error_message[:70], 14, GREY, center=(WIDTH // 2, HEIGHT - 18), bold=False)
        pygame.display.flip()
        clock.tick(FPS)


def leaderboard_screen(screen, clock):
    rows = db.top10()
    back = Button("Back", (WIDTH // 2, HEIGHT - 40))
    cols = [(30, "#"), (80, "Username"), (260, "Score"), (350, "Level"), (430, "Date")]
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                quit_game()
            if back.clicked(e) or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                return
        screen.fill(BG)
        text(screen, "Top 10 - All Time", 36, WHITE, center=(WIDTH // 2, 36))
        for x, h in cols:
            text(screen, h, 18, ACCENT, topleft=(x, 78))
        y = 110
        if not rows:
            msg = "No results yet" if db.available else "Database not connected"
            text(screen, msg, 20, GREY, center=(WIDTH // 2, 250), bold=False)
        for i, (name, score, level, played) in enumerate(rows, 1):
            vals = [i, name[:14], score, level, played.strftime("%Y-%m-%d")]
            for (x, _), v in zip(cols, vals):
                text(screen, v, 17, WHITE, topleft=(x, y), bold=False)
            y += 34
        back.draw(screen)
        pygame.display.flip()
        clock.tick(FPS)


def settings_screen(screen, clock, settings):
    grid_b = Button("", (WIDTH // 2, 170), 300)
    sound_b = Button("", (WIDTH // 2, 230), 300)
    color_b = Button("Change snake color", (WIDTH // 2, 290), 300)
    save_b = Button("Save & Back", (WIDTH // 2, 420), 300)
    while True:
        grid_b.label = f"Grid: {'ON' if settings['grid'] else 'OFF'}"
        sound_b.label = f"Sound: {'ON' if settings['sound'] else 'OFF'}"
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                quit_game()
            if grid_b.clicked(e):
                settings["grid"] = not settings["grid"]
            if sound_b.clicked(e):
                settings["sound"] = not settings["sound"]
            if color_b.clicked(e):
                cur = list(settings["snake_color"])
                i = SNAKE_COLORS.index(cur) if cur in SNAKE_COLORS else -1
                settings["snake_color"] = SNAKE_COLORS[(i + 1) % len(SNAKE_COLORS)]
            if save_b.clicked(e) or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
                save_settings(settings)
                return
        screen.fill(BG)
        text(screen, "Settings", 40, WHITE, center=(WIDTH // 2, 80))
        for b in (grid_b, sound_b, color_b, save_b):
            b.draw(screen)
        # colour preview
        for i in range(5):
            r = pygame.Rect(WIDTH // 2 - 60 + i * 24, 340, 22, 22)
            pygame.draw.rect(screen, settings["snake_color"], r, border_radius=5)
        text(screen, f"RGB {tuple(settings['snake_color'])}", 16, GREY, center=(WIDTH // 2, 380), bold=False)
        pygame.display.flip()
        clock.tick(FPS)


def game_over_screen(screen, clock, result, best, saved):
    retry = Button("Retry", (WIDTH // 2, 340))
    menu = Button("Main Menu", (WIDTH // 2, 400))
    while True:
        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                quit_game()
            if retry.clicked(e):
                return "retry"
            if menu.clicked(e):
                return "menu"
        screen.fill(BG)
        text(screen, "GAME OVER", 52, RED, center=(WIDTH // 2, 80))
        text(screen, f"Score: {result['score']}", 28, WHITE, center=(WIDTH // 2, 160))
        text(screen, f"Level reached: {result['level']}", 28, WHITE, center=(WIDTH // 2, 205))
        text(screen, f"Personal best: {best}", 28, ACCENT, center=(WIDTH // 2, 250))
        note = "Result saved to database" if saved else "Result not saved (no database)"
        text(screen, note, 16, GREY, center=(WIDTH // 2, 290), bold=False)
        retry.draw(screen)
        menu.draw(screen)
        pygame.display.flip()
        clock.tick(FPS)


# ------------------------------------------------------------ main
def main():
    pygame.mixer.pre_init(44100, -16, 2, 512)
    pygame.init()
    try:
        pygame.mixer.init()
    except pygame.error:
        pass
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Snake - TSIS 4")
    clock = pygame.time.Clock()
    settings = load_settings()
    db.init_db()
    username = ""

    while True:
        action, username = main_menu(screen, clock, username)
        if action == "quit":
            break
        if action == "leaderboard":
            leaderboard_screen(screen, clock)
        elif action == "settings":
            settings_screen(screen, clock, settings)
        elif action == "play":
            while True:
                best = db.personal_best(username)          # fetched at game start
                result = SnakeGame(screen, clock, settings, username, best).run()
                saved = db.save_result(username, result["score"], result["level"])
                best = max(best, result["score"])
                if game_over_screen(screen, clock, result, best, saved) != "retry":
                    break
    pygame.quit()


if __name__ == "__main__":
    main()
