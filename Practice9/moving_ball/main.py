"""Moving Ball game: move a red ball with the arrow keys (20 px per press)."""
import pygame
from ball import Ball

WIDTH, HEIGHT = 600, 400
WHITE = (255, 255, 255)
FPS = 60

# Arrow key -> (dx, dy) direction
DIRECTIONS = {
    pygame.K_UP: (0, -1),
    pygame.K_DOWN: (0, 1),
    pygame.K_LEFT: (-1, 0),
    pygame.K_RIGHT: (1, 0),
}


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Moving Ball")
    clock = pygame.time.Clock()

    ball = Ball(WIDTH // 2, HEIGHT // 2)  # radius 25 -> 50x50 px

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key in DIRECTIONS:
                    dx, dy = DIRECTIONS[event.key]
                    ball.move(dx, dy, WIDTH, HEIGHT)  # off-screen moves are ignored

        screen.fill(WHITE)
        ball.draw(screen)
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
