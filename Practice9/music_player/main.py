"""Music Player with keyboard controls.

P = Play, S = Stop, N = Next, B = Back (previous), Q = Quit
"""
import os
import pygame
from player import MusicPlayer

WIDTH, HEIGHT = 640, 360
BG = (24, 26, 33)
FG = (235, 235, 235)
ACCENT = (80, 200, 120)
MUTED = (140, 145, 155)
MUSIC_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "music")


def fmt(seconds):
    seconds = int(seconds)
    return f"{seconds // 60}:{seconds % 60:02d}"


def draw(screen, player, fonts):
    big, mid, small = fonts
    screen.fill(BG)
    screen.blit(big.render("Music Player", True, FG), (30, 25))

    status = "Playing" if player.playing else "Stopped"
    color = ACCENT if player.playing else MUTED
    screen.blit(mid.render(status, True, color), (30, 90))

    total = len(player.playlist)
    track = f"Track {player.index + 1}/{total}: {player.current_name}" if total else player.current_name
    screen.blit(mid.render(track, True, FG), (30, 125))

    # progress bar
    pos, length = player.position(), player.length()
    bar = pygame.Rect(30, 175, WIDTH - 60, 14)
    pygame.draw.rect(screen, (60, 64, 75), bar, border_radius=7)
    if length > 0:
        filled = bar.copy()
        filled.width = int(bar.width * min(pos / length, 1))
        pygame.draw.rect(screen, ACCENT, filled, border_radius=7)
    time_text = f"{fmt(pos)} / {fmt(length)}" if length else fmt(pos)
    screen.blit(small.render(time_text, True, MUTED), (30, 198))

    help_lines = ["P - Play    S - Stop    N - Next    B - Back    Q - Quit"]
    for i, line in enumerate(help_lines):
        screen.blit(small.render(line, True, MUTED), (30, 300 + i * 24))
    pygame.display.flip()


def main():
    pygame.init()
    pygame.mixer.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Music Player")
    fonts = (pygame.font.SysFont("Arial", 36, bold=True),
             pygame.font.SysFont("Arial", 24),
             pygame.font.SysFont("Arial", 18))
    clock = pygame.time.Clock()
    player = MusicPlayer(MUSIC_DIR)

    actions = {
        pygame.K_p: player.play,
        pygame.K_s: player.stop,
        pygame.K_n: player.next,
        pygame.K_b: player.previous,
    }

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_q, pygame.K_ESCAPE):
                    running = False
                elif event.key in actions:
                    actions[event.key]()
        player.update()
        draw(screen, player, fonts)
        clock.tick(30)

    pygame.mixer.music.stop()
    pygame.quit()


if __name__ == "__main__":
    main()
