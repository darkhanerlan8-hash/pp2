"""Snake gameplay: weighted/timed food, poison, power-ups, obstacles, levels."""
import array
import math
import random
from collections import deque

import pygame

from config import (CELL, COLS, ROWS, HUD_H, WIDTH, FPS, START_SPEED, SPEED_PER_LEVEL,
                    FOOD_PER_LEVEL, OBSTACLE_START_LEVEL, POWERUP_FIELD_TIME,
                    POWERUP_EFFECT_TIME, FOOD_TIMER, BG, GRID, WHITE, GREY, RED, POISON, WALL)

UP, DOWN, LEFT, RIGHT = (0, -1), (0, 1), (-1, 0), (1, 0)

# (points, colour, weight, timed?)
FOOD_TYPES = [
    (1, (240, 200, 60), 60, False),
    (2, (255, 140, 40), 25, False),
    (3, (90, 200, 255), 15, True),    # worth more, disappears after FOOD_TIMER
]
POWERUPS = {
    "speed": ((255, 220, 0), "Speed boost"),
    "slow": ((120, 160, 255), "Slow motion"),
    "shield": ((80, 230, 160), "Shield"),
}


def make_sound(freq, ms, volume=0.35, slide=0.0):
    init = pygame.mixer.get_init()
    if not init:
        return None
    rate = init[0]
    n = int(rate * ms / 1000)
    buf = array.array("h")
    for i in range(n):
        f = freq + slide * i / n
        v = int(32767 * volume * (1 - i / n) * math.sin(2 * math.pi * f * i / rate))
        buf.extend((v, v))
    return pygame.mixer.Sound(buffer=buf.tobytes())


class Food:
    def __init__(self, pos, now, poison=False):
        self.pos = pos
        self.poison = poison
        if poison:
            self.points, self.color, self.timed = 0, POISON, True
        else:
            pts, color, _, timed = random.choices(FOOD_TYPES, weights=[f[2] for f in FOOD_TYPES])[0]
            self.points, self.color, self.timed = pts, color, timed
        self.born = now

    def expired(self, now):
        return self.timed and now - self.born > FOOD_TIMER


class SnakeGame:
    def __init__(self, screen, clock, settings, username, best):
        self.screen, self.clock = screen, clock
        self.settings = settings
        self.username = username
        self.best = best
        self.color = tuple(settings["snake_color"])
        self.font = pygame.font.SysFont("arial", 18, bold=True)
        self.small = pygame.font.SysFont("arial", 14)
        self.sound_on = settings["sound"] and pygame.mixer.get_init() is not None
        self.snd_eat = make_sound(900, 80) if self.sound_on else None
        self.snd_bad = make_sound(200, 300, slide=-100) if self.sound_on else None
        self.snd_power = make_sound(500, 200, slide=500) if self.sound_on else None

        cx, cy = COLS // 2, ROWS // 2
        self.snake = deque([(cx, cy), (cx - 1, cy), (cx - 2, cy)])
        self.direction = RIGHT
        self.next_dir = RIGHT
        self.score = 0
        self.level = 1
        self.eaten = 0
        self.obstacles = set()
        self.foods = []
        self.poison = None
        self.powerup = None
        now = pygame.time.get_ticks()
        self.foods.append(Food(self.free_cell(), now))
        self.next_poison = now + random.randint(4000, 8000)
        self.powerup = None            # (type, pos, spawned_at) on the field
        self.next_powerup = now + random.randint(5000, 9000)
        self.effect = None             # (type, end_time) - speed / slow
        self.shield = False
        self.last_move = now

    # ---------------------------------------------------------- helpers
    def occupied(self):
        cells = set(self.snake) | self.obstacles | {f.pos for f in self.foods}
        if self.poison:
            cells.add(self.poison.pos)
        if self.powerup:
            cells.add(self.powerup[1])
        return cells

    def free_cell(self):
        """Random empty cell (never on the snake, obstacles, food or power-ups)."""
        busy = self.occupied()
        free = [(x, y) for x in range(COLS) for y in range(ROWS) if (x, y) not in busy]
        return random.choice(free)

    def speed(self):
        base = START_SPEED + (self.level - 1) * SPEED_PER_LEVEL
        if self.effect:
            base *= 1.6 if self.effect[0] == "speed" else 0.55
        return base

    def play(self, snd):
        if snd:
            snd.play()

    # ---------------------------------------------------------- obstacles
    def reachable(self, start, blocked):
        """Flood fill: number of free cells reachable from start."""
        seen = {start}
        queue = deque([start])
        while queue:
            x, y = queue.popleft()
            for dx, dy in (UP, DOWN, LEFT, RIGHT):
                n = (x + dx, y + dy)
                if 0 <= n[0] < COLS and 0 <= n[1] < ROWS and n not in seen and n not in blocked:
                    seen.add(n)
                    queue.append(n)
        return len(seen)

    def place_obstacles(self):
        """New random wall blocks for this level, never trapping the snake."""
        count = 4 + (self.level - OBSTACLE_START_LEVEL) * 3
        head = self.snake[0]
        # keep the snake's surroundings and the path straight ahead clear
        safe = {(head[0] + dx, head[1] + dy) for dx in range(-3, 4) for dy in range(-3, 4)}
        for i in range(1, 7):
            safe.add((head[0] + self.direction[0] * i, head[1] + self.direction[1] * i))
        food_cells = {f.pos for f in self.foods}
        for _ in range(50):     # retry until the layout leaves the arena open
            blocks = set()
            while len(blocks) < count:
                x, y = random.randrange(COLS), random.randrange(ROWS)
                # small 1x1 or 2x1 blocks
                shape = [(x, y)] if random.random() < 0.5 else [(x, y), (x + 1, y)] if random.random() < 0.5 else [(x, y), (x, y + 1)]
                if all(0 <= cx < COLS and 0 <= cy < ROWS and (cx, cy) not in safe
                       and (cx, cy) not in self.snake and (cx, cy) not in food_cells for cx, cy in shape):
                    blocks.update(shape)
            free_total = COLS * ROWS - len(blocks) - len(self.snake)
            blocked = blocks | set(list(self.snake)[1:])
            if self.reachable(head, blocked) >= free_total * 0.95:
                self.obstacles = blocks
                break
        if self.poison and self.poison.pos in self.obstacles:
            self.poison = None
        if self.powerup and self.powerup[1] in self.obstacles:
            self.powerup = None

    # ---------------------------------------------------------- update
    def handle_key(self, key):
        mapping = {pygame.K_UP: UP, pygame.K_w: UP, pygame.K_DOWN: DOWN, pygame.K_s: DOWN,
                   pygame.K_LEFT: LEFT, pygame.K_a: LEFT, pygame.K_RIGHT: RIGHT, pygame.K_d: RIGHT}
        d = mapping.get(key)
        if d and (d[0] != -self.direction[0] or d[1] != -self.direction[1]):
            self.next_dir = d

    def spawn_items(self, now):
        self.foods = [f for f in self.foods if not f.expired(now)]
        if not self.foods:
            self.foods.append(Food(self.free_cell(), now))
        if self.poison and self.poison.expired(now):
            self.poison = None
            self.next_poison = now + random.randint(4000, 9000)
        if not self.poison and now >= self.next_poison:
            self.poison = Food(self.free_cell(), now, poison=True)
        # only one power-up on the field; it disappears after 8 s
        if self.powerup and now - self.powerup[2] > POWERUP_FIELD_TIME:
            self.powerup = None
            self.next_powerup = now + random.randint(5000, 9000)
        if not self.powerup and now >= self.next_powerup:
            self.powerup = (random.choice(list(POWERUPS)), self.free_cell(), now)
        if self.effect and now >= self.effect[1]:
            self.effect = None

    def step(self, now):
        """Moves the snake one cell. Returns False on game over."""
        self.direction = self.next_dir
        hx, hy = self.snake[0]
        new = (hx + self.direction[0], hy + self.direction[1])

        hits_wall = not (0 <= new[0] < COLS and 0 <= new[1] < ROWS)
        hits_obstacle = new in self.obstacles
        will_grow = any(f.pos == new for f in self.foods)
        body = list(self.snake) if will_grow else list(self.snake)[:-1]
        hits_self = new in body

        if hits_wall or hits_obstacle or hits_self:
            if not self.shield:
                self.play(self.snd_bad)
                return False
            self.shield = False            # shield absorbs this one collision
            self.play(self.snd_power)
            if hits_wall:                  # come out on the opposite side
                new = (new[0] % COLS, new[1] % ROWS)
                if new in self.obstacles or new in body:
                    return True            # stay in place this tick
            if new in self.obstacles:
                return True

        self.snake.appendleft(new)
        grew = False
        for f in list(self.foods):
            if f.pos == new:
                self.foods.remove(f)
                self.score += f.points * self.level
                self.eaten += 1
                grew = True
                self.play(self.snd_eat)
                if self.eaten % FOOD_PER_LEVEL == 0:
                    self.level_up()
                self.foods.append(Food(self.free_cell(), now))
        if not grew:
            self.snake.pop()

        if self.poison and self.poison.pos == new:
            self.poison = None
            self.next_poison = now + random.randint(4000, 9000)
            self.play(self.snd_bad)
            for _ in range(2):
                if self.snake:
                    self.snake.pop()
            if len(self.snake) <= 1:
                return False

        if self.powerup and self.powerup[1] == new:
            ptype = self.powerup[0]
            self.powerup = None
            self.next_powerup = now + random.randint(6000, 10000)
            self.play(self.snd_power)
            if ptype == "shield":
                self.shield = True
            else:
                self.effect = (ptype, now + POWERUP_EFFECT_TIME)
        return True

    def level_up(self):
        self.level += 1
        if self.level >= OBSTACLE_START_LEVEL:
            self.place_obstacles()

    # ---------------------------------------------------------- draw
    def cell_rect(self, pos):
        return pygame.Rect(pos[0] * CELL, pos[1] * CELL + HUD_H, CELL, CELL)

    def draw(self, now):
        self.screen.fill(BG)
        if self.settings["grid"]:
            for x in range(COLS + 1):
                pygame.draw.line(self.screen, GRID, (x * CELL, HUD_H), (x * CELL, HUD_H + ROWS * CELL))
            for y in range(ROWS + 1):
                pygame.draw.line(self.screen, GRID, (0, HUD_H + y * CELL), (WIDTH, HUD_H + y * CELL))
        for b in self.obstacles:
            r = self.cell_rect(b)
            pygame.draw.rect(self.screen, WALL, r)
            pygame.draw.rect(self.screen, (70, 70, 80), r, 2)
        for f in self.foods:
            r = self.cell_rect(f.pos)
            if f.timed and now - f.born > FOOD_TIMER - 1500 and (now // 150) % 2:
                continue
            pygame.draw.circle(self.screen, f.color, r.center, CELL // 2 - 2)
        if self.poison:
            r = self.cell_rect(self.poison.pos)
            pygame.draw.circle(self.screen, POISON, r.center, CELL // 2 - 2)
            pygame.draw.line(self.screen, (255, 120, 120), (r.left + 6, r.top + 6), (r.right - 6, r.bottom - 6), 2)
            pygame.draw.line(self.screen, (255, 120, 120), (r.right - 6, r.top + 6), (r.left + 6, r.bottom - 6), 2)
        if self.powerup:
            ptype, pos, born = self.powerup
            if not (now - born > POWERUP_FIELD_TIME - 2000 and (now // 150) % 2):
                r = self.cell_rect(pos).inflate(-2, -2)
                pygame.draw.rect(self.screen, POWERUPS[ptype][0], r, border_radius=5)
                t = self.font.render({"speed": "+", "slow": "-", "shield": "S"}[ptype], True, (20, 20, 20))
                self.screen.blit(t, t.get_rect(center=r.center))
        for i, seg in enumerate(self.snake):
            r = self.cell_rect(seg).inflate(-2, -2)
            c = self.color if i else tuple(min(255, v + 50) for v in self.color)
            pygame.draw.rect(self.screen, c, r, border_radius=5)
        if self.shield:
            pygame.draw.rect(self.screen, POWERUPS["shield"][0], self.cell_rect(self.snake[0]).inflate(6, 6), 2, border_radius=6)

        # HUD
        pygame.draw.rect(self.screen, (28, 30, 40), (0, 0, WIDTH, HUD_H))
        hud = f"Score {self.score}   Level {self.level}   Best {max(self.best, self.score)}"
        self.screen.blit(self.font.render(hud, True, WHITE), (10, 12))
        status = []
        if self.effect:
            status.append(f"{POWERUPS[self.effect[0]][1]} {max(0, self.effect[1] - now) / 1000:.1f}s")
        if self.shield:
            status.append("Shield ready")
        if status:
            t = self.font.render("  |  ".join(status), True, (255, 220, 120))
            self.screen.blit(t, (WIDTH - t.get_width() - 10, 12))
        pygame.display.flip()

    # ---------------------------------------------------------- loop
    def run(self, max_frames=None, autopilot=False):
        """Plays one game. Returns dict with score and level."""
        frames = 0
        while True:
            now = pygame.time.get_ticks()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    raise SystemExit
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return self.result()
                    self.handle_key(event.key)
            self.spawn_items(now)
            if autopilot:
                self.autopilot()
            if now - self.last_move >= 1000 / self.speed():
                self.last_move = now
                if not self.step(now):
                    self.draw(now)
                    pygame.time.wait(400)
                    return self.result()
            self.draw(now)
            self.clock.tick(FPS)
            frames += 1
            if max_frames and frames >= max_frames:
                return self.result()

    def autopilot(self):
        """Used only for automated testing: steer towards food, avoid danger."""
        head = self.snake[0]
        target = self.foods[0].pos
        body = set(list(self.snake)[:-1]) | self.obstacles
        if self.poison:
            body.add(self.poison.pos)
        best, best_d = None, None
        for d in (UP, DOWN, LEFT, RIGHT):
            if d[0] == -self.direction[0] and d[1] == -self.direction[1]:
                continue
            n = (head[0] + d[0], head[1] + d[1])
            if not (0 <= n[0] < COLS and 0 <= n[1] < ROWS) or n in body:
                continue
            dist = abs(n[0] - target[0]) + abs(n[1] - target[1])
            if best_d is None or dist < best_d:
                best, best_d = d, dist
        if best:
            self.next_dir = best

    def result(self):
        return {"username": self.username, "score": self.score, "level": self.level}
