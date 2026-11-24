"""Mickey's Clock: minutes and seconds shown by two rotating gloved hands."""
import pygame
from clock import MickeyClock

WIDTH, HEIGHT = 700, 760
BG = (245, 245, 245)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Mickey's Clock")
    timer = pygame.time.Clock()
    mickey = MickeyClock(center=(WIDTH // 2, 340), radius=300)

    # Redraw once per second, in sync with the system clock.
    TICK = pygame.USEREVENT + 1
    pygame.time.set_timer(TICK, 1000)

    running = True
    redraw = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                running = False
            elif event.type == TICK:
                redraw = True
        if redraw:
            screen.fill(BG)
            mickey.draw(screen)
            pygame.display.flip()
            redraw = False
        timer.tick(30)

    pygame.quit()


if __name__ == "__main__":
    main()
