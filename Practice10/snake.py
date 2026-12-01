"""
Practice 10 - Snake

Added functionality:
  1. Wall (border) collision: the game ends if the snake hits a wall or leaves the field
  2. Food appears at a random position that is not on a wall and not on the snake
  3. Levels: every 3 foods the player moves to the next level
  4. Speed increases with every new level
  5. Score and level counters
  6. Code is commented

Controls: arrow keys, ESC to quit.
"""

import random
import sys

import pygame

pygame.init()

# ---------------- Settings ----------------
CELL = 20                  # size of one cell in pixels
COLS, ROWS = 30, 30        # field size in cells
WIDTH, HEIGHT = COLS * CELL, ROWS * CELL
PANEL = 40                 # height of the info panel on top

FOODS_PER_LEVEL = 3        # how many foods are needed for the next level
START_SPEED = 6            # moves per second on level 1
SPEED_STEP = 2             # extra moves per second for each level

# Colors
BLACK = (15, 15, 15)
WHITE = (240, 240, 240)
GREEN = (60, 200, 90)
DARK_GREEN = (30, 130, 60)
RED = (230, 60, 60)
WALL_COLOR = (110, 110, 120)

screen = pygame.display.set_mode((WIDTH, HEIGHT + PANEL))
pygame.display.set_caption("Snake")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Verdana", 20)
big_font = pygame.font.SysFont("Verdana", 48)

# Walls: the border of the field (one cell thick)
WALLS = set()
for x in range(COLS):
    WALLS.add((x, 0))
    WALLS.add((x, ROWS - 1))
for y in range(ROWS):
    WALLS.add((0, y))
    WALLS.add((COLS - 1, y))


def random_food_position(snake):
    """Return a random free cell: not a wall and not part of the snake."""
    free_cells = [(x, y) for x in range(COLS) for y in range(ROWS)
                  if (x, y) not in WALLS and (x, y) not in snake]
    return random.choice(free_cells)


def draw_cell(pos, color):
    """Draw one cell of the field (y is shifted down by the info panel)."""
    x, y = pos
    pygame.draw.rect(screen, color, (x * CELL, y * CELL + PANEL, CELL - 1, CELL - 1))


def game_over_screen(score, level):
    """Show the final result for 2 seconds and close the game."""
    screen.fill(BLACK)
    text = big_font.render("Game Over", True, RED)
    info = font.render(f"Score: {score}   Level: {level}", True, WHITE)
    screen.blit(text, text.get_rect(center=(WIDTH // 2, HEIGHT // 2)))
    screen.blit(info, info.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 50)))
    pygame.display.flip()
    pygame.time.wait(2000)
    pygame.quit()
    sys.exit()


def main():
    # The snake is a list of cells, the head is the first element
    snake = [(COLS // 2, ROWS // 2), (COLS // 2 - 1, ROWS // 2), (COLS // 2 - 2, ROWS // 2)]
    direction = (1, 0)        # moving right
    next_direction = direction
    food = random_food_position(snake)

    score = 0
    level = 1

    while True:
        # ---------- Input ----------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                # The snake can not turn back into itself
                if event.key == pygame.K_UP and direction != (0, 1):
                    next_direction = (0, -1)
                elif event.key == pygame.K_DOWN and direction != (0, -1):
                    next_direction = (0, 1)
                elif event.key == pygame.K_LEFT and direction != (1, 0):
                    next_direction = (-1, 0)
                elif event.key == pygame.K_RIGHT and direction != (-1, 0):
                    next_direction = (1, 0)
        direction = next_direction

        # ---------- Move ----------
        head = (snake[0][0] + direction[0], snake[0][1] + direction[1])

        # 1. Wall collision or leaving the playing area
        out_of_field = not (0 <= head[0] < COLS and 0 <= head[1] < ROWS)
        if out_of_field or head in WALLS:
            game_over_screen(score, level)

        # Collision with itself
        if head in snake:
            game_over_screen(score, level)

        snake.insert(0, head)

        if head == food:
            # Ate food: the snake grows (we don't remove the tail)
            score += 1
            # 3. Next level every FOODS_PER_LEVEL foods
            if score % FOODS_PER_LEVEL == 0:
                level += 1
            # 2. New food on a free cell
            food = random_food_position(snake)
        else:
            snake.pop()  # normal move: remove the tail

        # ---------- Draw ----------
        screen.fill(BLACK)
        for wall in WALLS:
            draw_cell(wall, WALL_COLOR)
        draw_cell(food, RED)
        for i, part in enumerate(snake):
            draw_cell(part, GREEN if i == 0 else DARK_GREEN)

        # 5. Score and level counter on the top panel
        pygame.draw.rect(screen, (40, 40, 50), (0, 0, WIDTH, PANEL))
        text = font.render(f"Score: {score}    Level: {level}", True, WHITE)
        screen.blit(text, (10, 8))

        pygame.display.flip()

        # 4. Speed grows with the level
        clock.tick(START_SPEED + (level - 1) * SPEED_STEP)


if __name__ == "__main__":
    main()
