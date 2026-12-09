"""Menus and screens drawn with Pygame only (no external UI libraries)."""
import sys
import pygame

from persistence import CAR_COLORS, DIFFICULTIES, load_leaderboard, save_settings

WIDTH, HEIGHT = 480, 700
FPS = 60

BG = (25, 25, 32)
PANEL = (40, 40, 52)
WHITE = (240, 240, 240)
GREY = (160, 160, 170)
ACCENT = (230, 60, 60)
GREEN = (60, 190, 90)


def font(size, bold=True):
    return pygame.font.SysFont("arial", size, bold=bold)


def draw_text(surface, text, size, color, center=None, topleft=None, bold=True):
    img = font(size, bold).render(str(text), True, color)
    rect = img.get_rect()
    if center:
        rect.center = center
    elif topleft:
        rect.topleft = topleft
    surface.blit(img, rect)
    return rect


class Button:
    def __init__(self, text, center, width=260, height=54):
        self.text = text
        self.rect = pygame.Rect(0, 0, width, height)
        self.rect.center = center

    def draw(self, surface):
        hover = self.rect.collidepoint(pygame.mouse.get_pos())
        pygame.draw.rect(surface, ACCENT if hover else PANEL, self.rect, border_radius=10)
        pygame.draw.rect(surface, ACCENT, self.rect, 2, border_radius=10)
        draw_text(surface, self.text, 24, WHITE, center=self.rect.center)

    def clicked(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.rect.collidepoint(event.pos)


def _quit():
    pygame.quit()
    sys.exit()


def main_menu(screen, clock):
    """Returns 'play', 'leaderboard', 'settings' or 'quit'."""
    buttons = {
        "play": Button("Play", (WIDTH // 2, 300)),
        "leaderboard": Button("Leaderboard", (WIDTH // 2, 370)),
        "settings": Button("Settings", (WIDTH // 2, 440)),
        "quit": Button("Quit", (WIDTH // 2, 510)),
    }
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "quit"
            for name, b in buttons.items():
                if b.clicked(event):
                    return name
        screen.fill(BG)
        draw_text(screen, "RACER", 64, ACCENT, center=(WIDTH // 2, 150))
        draw_text(screen, "TSIS 3 - Advanced Driving", 20, GREY, center=(WIDTH // 2, 205), bold=False)
        for b in buttons.values():
            b.draw(screen)
        pygame.display.flip()
        clock.tick(FPS)


def username_screen(screen, clock, default=""):
    """Keyboard text entry. Returns the username or None if the player goes back."""
    name = default
    ok = Button("Start", (WIDTH // 2, 420))
    back = Button("Back", (WIDTH // 2, 490))
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                _quit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and name.strip():
                    return name.strip()
                if event.key == pygame.K_ESCAPE:
                    return None
                if event.key == pygame.K_BACKSPACE:
                    name = name[:-1]
                elif event.unicode and event.unicode.isprintable() and len(name) < 14:
                    name += event.unicode
            if ok.clicked(event) and name.strip():
                return name.strip()
            if back.clicked(event):
                return None
        screen.fill(BG)
        draw_text(screen, "Enter your name", 36, WHITE, center=(WIDTH // 2, 220))
        box = pygame.Rect(0, 0, 320, 56)
        box.center = (WIDTH // 2, 310)
        pygame.draw.rect(screen, PANEL, box, border_radius=8)
        pygame.draw.rect(screen, ACCENT, box, 2, border_radius=8)
        cursor = "|" if (pygame.time.get_ticks() // 500) % 2 == 0 else ""
        draw_text(screen, name + cursor, 28, WHITE, center=box.center)
        ok.draw(screen)
        back.draw(screen)
        pygame.display.flip()
        clock.tick(FPS)


def settings_screen(screen, clock, settings):
    """Changes are saved to settings.json immediately."""
    colors = list(CAR_COLORS.keys())
    sound_b = Button("", (WIDTH // 2, 260), 320)
    color_b = Button("", (WIDTH // 2, 340), 320)
    diff_b = Button("", (WIDTH // 2, 420), 320)
    back = Button("Back", (WIDTH // 2, 560))
    while True:
        sound_b.text = f"Sound: {'ON' if settings['sound'] else 'OFF'}"
        color_b.text = f"Car color: {settings['car_color']}"
        diff_b.text = f"Difficulty: {settings['difficulty']}"
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                _quit()
            changed = False
            if sound_b.clicked(event):
                settings["sound"] = not settings["sound"]
                changed = True
            if color_b.clicked(event):
                i = colors.index(settings["car_color"])
                settings["car_color"] = colors[(i + 1) % len(colors)]
                changed = True
            if diff_b.clicked(event):
                i = DIFFICULTIES.index(settings["difficulty"])
                settings["difficulty"] = DIFFICULTIES[(i + 1) % len(DIFFICULTIES)]
                changed = True
            if changed:
                save_settings(settings)
            if back.clicked(event) or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                save_settings(settings)
                return
        screen.fill(BG)
        draw_text(screen, "Settings", 44, WHITE, center=(WIDTH // 2, 150))
        for b in (sound_b, color_b, diff_b, back):
            b.draw(screen)
        # car colour preview
        car = pygame.Rect(0, 0, 40, 70)
        car.center = (WIDTH // 2, 490)
        pygame.draw.rect(screen, CAR_COLORS[settings["car_color"]], car, border_radius=8)
        pygame.display.flip()
        clock.tick(FPS)


def leaderboard_screen(screen, clock):
    board = load_leaderboard()
    back = Button("Back", (WIDTH // 2, 630))
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                _quit()
            if back.clicked(event) or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                return
        screen.fill(BG)
        draw_text(screen, "Top 10", 44, WHITE, center=(WIDTH // 2, 60))
        y = 120
        for x, h in ((30, "#"), (80, "Name"), (270, "Score"), (370, "Dist")):
            draw_text(screen, h, 20, ACCENT, topleft=(x, y))
        y += 36
        if not board:
            draw_text(screen, "No results yet", 22, GREY, center=(WIDTH // 2, 300), bold=False)
        for i, e in enumerate(board, 1):
            draw_text(screen, i, 20, WHITE, topleft=(30, y), bold=False)
            draw_text(screen, e.get("name", "?")[:12], 20, WHITE, topleft=(80, y), bold=False)
            draw_text(screen, e.get("score", 0), 20, WHITE, topleft=(270, y), bold=False)
            draw_text(screen, f"{e.get('distance', 0)} m", 20, WHITE, topleft=(370, y), bold=False)
            y += 42
        back.draw(screen)
        pygame.display.flip()
        clock.tick(FPS)


def game_over_screen(screen, clock, result, rank):
    """Returns 'retry' or 'menu'."""
    retry = Button("Retry", (WIDTH // 2, 500))
    menu = Button("Main Menu", (WIDTH // 2, 570))
    title = "FINISH!" if result["finished"] else "GAME OVER"
    color = GREEN if result["finished"] else ACCENT
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                _quit()
            if retry.clicked(event):
                return "retry"
            if menu.clicked(event):
                return "menu"
        screen.fill(BG)
        draw_text(screen, title, 56, color, center=(WIDTH // 2, 140))
        draw_text(screen, result["name"], 26, GREY, center=(WIDTH // 2, 200))
        lines = [
            f"Score: {result['score']}",
            f"Distance: {result['distance']} m",
            f"Coins: {result['coins']}",
        ]
        for i, line in enumerate(lines):
            draw_text(screen, line, 30, WHITE, center=(WIDTH // 2, 270 + i * 50))
        if rank:
            draw_text(screen, f"New top-10 result: #{rank}", 22, GREEN, center=(WIDTH // 2, 430))
        retry.draw(screen)
        menu.draw(screen)
        pygame.display.flip()
        clock.tick(FPS)
