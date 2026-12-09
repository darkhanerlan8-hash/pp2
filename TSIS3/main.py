"""TSIS 3 - Racer: entry point. Run:  python main.py"""
import pygame

import persistence
import ui
from racer import RacerGame


def main():
    pygame.mixer.pre_init(44100, -16, 2, 512)
    pygame.init()
    try:
        pygame.mixer.init()
    except pygame.error:
        pass  # no audio device - the game still runs without sound
    screen = pygame.display.set_mode((ui.WIDTH, ui.HEIGHT))
    pygame.display.set_caption("Racer - TSIS 3")
    clock = pygame.time.Clock()
    settings = persistence.load_settings()   # loaded at startup

    while True:
        choice = ui.main_menu(screen, clock)
        if choice == "quit":
            break
        if choice == "leaderboard":
            ui.leaderboard_screen(screen, clock)
        elif choice == "settings":
            ui.settings_screen(screen, clock, settings)
        elif choice == "play":
            name = ui.username_screen(screen, clock, settings.get("last_username", ""))
            if not name:
                continue
            settings["last_username"] = name
            persistence.save_settings(settings)
            while True:
                result = RacerGame(screen, clock, settings, name).run()
                rank = persistence.add_score(name, result["score"], result["distance"], result["coins"])
                if ui.game_over_screen(screen, clock, result, rank) != "retry":
                    break
    pygame.quit()


if __name__ == "__main__":
    main()
