"""
Practice 11 - Racer
Extends the Racer from Practice 10.

New tasks:
  1. Coins with different weights appear randomly on the road
     (bronze = 1, silver = 3, gold = 5; heavier coins are rarer)
  2. The enemy gets faster every time the player earns N coins
  3. Code is commented

Controls: LEFT / RIGHT arrows to move, ESC to quit.
All graphics are drawn with shapes, so no image files are needed.
"""

import random
import sys

import pygame
from pygame.locals import *

pygame.init()

# ---------------- Settings ----------------
FPS = 60
FramePerSec = pygame.time.Clock()

SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (60, 60, 60)
RED = (220, 40, 40)
BLUE = (40, 90, 220)
YELLOW = (250, 210, 40)
GREEN = (40, 160, 60)

# Game variables
SPEED = 5          # speed of the road and coins
ENEMY_SPEED = 5    # speed of the enemy car
SCORE = 0          # number of enemies we dodged
COINS = 0          # total weight of collected coins

N = 10                 # every N coins the enemy becomes faster
ENEMY_SPEED_STEP = 1   # how much faster the enemy becomes
next_boost = N         # coin total at which the next boost happens

# Coin types: (weight, color, radius, chance)
COIN_TYPES = [
    (1, (205, 127, 50), 10, 60),   # bronze - common
    (3, (192, 192, 192), 12, 30),  # silver
    (5, (250, 210, 40), 14, 10),   # gold - rare
]

# Fonts
font = pygame.font.SysFont("Verdana", 60)
font_small = pygame.font.SysFont("Verdana", 20)
font_tiny = pygame.font.SysFont("Verdana", 12, bold=True)
game_over = font.render("Game Over", True, BLACK)

# Window
DISPLAYSURF = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Racer")

ROAD_LEFT = 40                      # x where the road starts
ROAD_RIGHT = SCREEN_WIDTH - 40      # x where the road ends


def make_car(color):
    """Draw a simple car on a surface and return it (replaces Player.png / Enemy.png)."""
    car = pygame.Surface((40, 70), pygame.SRCALPHA)
    pygame.draw.rect(car, color, (0, 0, 40, 70), border_radius=8)
    pygame.draw.rect(car, (180, 220, 255), (6, 12, 28, 14), border_radius=3)  # windshield
    pygame.draw.rect(car, (180, 220, 255), (6, 48, 28, 10), border_radius=3)  # rear window
    return car


class Enemy(pygame.sprite.Sprite):
    """Enemy car that drives down the road."""

    def __init__(self):
        super().__init__()
        self.image = make_car(RED)
        self.rect = self.image.get_rect()
        self.reset()

    def reset(self):
        # Put the enemy above the screen at a random x on the road
        self.rect.center = (random.randint(ROAD_LEFT + 20, ROAD_RIGHT - 20), -40)

    def move(self):
        global SCORE
        self.rect.move_ip(0, ENEMY_SPEED)
        # When the enemy leaves the screen we get a point and it comes back from the top
        if self.rect.top > SCREEN_HEIGHT:
            SCORE += 1
            self.reset()


class Player(pygame.sprite.Sprite):
    """Car controlled by the player."""

    def __init__(self):
        super().__init__()
        self.image = make_car(BLUE)
        self.rect = self.image.get_rect()
        self.rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT - 80)

    def move(self):
        pressed_keys = pygame.key.get_pressed()
        # Move left/right but stay on the road
        if self.rect.left > ROAD_LEFT and pressed_keys[K_LEFT]:
            self.rect.move_ip(-5, 0)
        if self.rect.right < ROAD_RIGHT and pressed_keys[K_RIGHT]:
            self.rect.move_ip(5, 0)


class Coin(pygame.sprite.Sprite):
    """Coin with a random weight that appears at a random place on the road."""

    def __init__(self):
        super().__init__()
        self.reset()

    def reset(self):
        # 1. Choose a coin type randomly, using the chances as weights
        weight, color, radius, _ = random.choices(
            COIN_TYPES, weights=[t[3] for t in COIN_TYPES])[0]
        self.weight = weight

        # Draw the coin: size and color depend on its weight
        self.image = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        pygame.draw.circle(self.image, color, (radius, radius), radius)
        pygame.draw.circle(self.image, BLACK, (radius, radius), radius, 1)
        label = font_tiny.render(str(weight), True, BLACK)
        self.image.blit(label, label.get_rect(center=(radius, radius)))

        # Random x on the road, random height above the screen,
        # so coins appear at random moments
        self.rect = self.image.get_rect()
        self.rect.center = (random.randint(ROAD_LEFT + 15, ROAD_RIGHT - 15),
                            random.randint(-400, -30))

    def move(self):
        self.rect.move_ip(0, SPEED)
        # Missed coin: send it back to the top
        if self.rect.top > SCREEN_HEIGHT:
            self.reset()


def draw_road(offset):
    """Draw grass, road and moving dashed center line (replaces AnimatedStreet.png)."""
    DISPLAYSURF.fill(GREEN)
    pygame.draw.rect(DISPLAYSURF, GRAY, (ROAD_LEFT, 0, ROAD_RIGHT - ROAD_LEFT, SCREEN_HEIGHT))
    # Dashes move down together with the speed to create the illusion of driving
    for y in range(-40, SCREEN_HEIGHT, 80):
        pygame.draw.rect(DISPLAYSURF, WHITE, (SCREEN_WIDTH // 2 - 4, y + offset, 8, 40))


# ---------------- Sprites ----------------
P1 = Player()
E1 = Enemy()
C1 = Coin()
C2 = Coin()  # two coins on the road at the same time

enemies = pygame.sprite.Group(E1)
coins = pygame.sprite.Group(C1, C2)
all_sprites = pygame.sprite.Group(P1, E1, C1, C2)

# Every second the game becomes a bit faster
INC_SPEED = pygame.USEREVENT + 1
pygame.time.set_timer(INC_SPEED, 1000)

road_offset = 0

# ---------------- Game loop ----------------
while True:
    for event in pygame.event.get():
        if event.type == INC_SPEED:
            SPEED += 0.2
        if event.type == QUIT or (event.type == KEYDOWN and event.key == K_ESCAPE):
            pygame.quit()
            sys.exit()

    # Background
    road_offset = (road_offset + SPEED) % 80
    draw_road(road_offset)

    # Score (dodged enemies) in the top left
    scores = font_small.render(f"Score: {SCORE}", True, BLACK)
    DISPLAYSURF.blit(scores, (10, 10))

    # Collected coins in the top right corner
    coins_text = font_small.render(f"Coins: {COINS}", True, BLACK)
    DISPLAYSURF.blit(coins_text, (SCREEN_WIDTH - coins_text.get_width() - 10, 10))
    speed_text = font_small.render(f"Enemy speed: {ENEMY_SPEED}", True, BLACK)
    DISPLAYSURF.blit(speed_text, (SCREEN_WIDTH - speed_text.get_width() - 10, 35))

    # Move and draw all sprites
    for entity in all_sprites:
        entity.move()
        DISPLAYSURF.blit(entity.image, entity.rect)

    # Player picks up a coin
    for coin in pygame.sprite.spritecollide(P1, coins, False):
        COINS += coin.weight   # heavier coins give more
        coin.reset()

    # 2. Every N coins the enemy becomes faster
    while COINS >= next_boost:
        ENEMY_SPEED += ENEMY_SPEED_STEP
        next_boost += N

    # Player hits an enemy -> game over
    if pygame.sprite.spritecollideany(P1, enemies):
        DISPLAYSURF.fill(RED)
        DISPLAYSURF.blit(game_over, (30, 250))
        pygame.display.update()
        for entity in all_sprites:
            entity.kill()
        pygame.time.wait(2000)
        pygame.quit()
        sys.exit()

    pygame.display.update()
    FramePerSec.tick(FPS)
