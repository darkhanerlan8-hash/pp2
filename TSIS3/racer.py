"""Racer gameplay: traffic, hazards, road events, power-ups, score and distance."""
import array
import math
import random
import pygame

from persistence import CAR_COLORS
from ui import WIDTH, HEIGHT, FPS, WHITE, GREY, ACCENT, GREEN, draw_text

ROAD_LEFT, ROAD_RIGHT = 40, 440
LANES = 4
LANE_W = (ROAD_RIGHT - ROAD_LEFT) // LANES

# difficulty -> (base speed px/frame, spawn multiplier, track length in metres)
DIFFICULTY = {
    "easy": (5.0, 0.7, 3000),
    "normal": (6.0, 1.0, 4000),
    "hard": (7.0, 1.4, 5000),
}

POWERUP_LIFETIME = 6000      # ms an uncollected power-up stays on the road
NITRO_DURATION = 4000        # ms (3-5 s)
COINS_PER_SPEEDUP = 5        # enemy speed increases every N coins
PIXELS_PER_METRE = 10


def lane_center(lane):
    return ROAD_LEFT + LANE_W * lane + LANE_W // 2


def make_sound(freq, ms, volume=0.4, slide=0.0):
    """Generate a simple tone, so the game needs no external sound files."""
    try:
        rate = pygame.mixer.get_init()[0]
    except TypeError:
        return None
    n = int(rate * ms / 1000)
    buf = array.array("h")
    for i in range(n):
        f = freq + slide * i / n
        env = 1 - i / n
        v = int(32767 * volume * env * math.sin(2 * math.pi * f * i / rate))
        buf.append(v)
        buf.append(v)  # stereo
    return pygame.mixer.Sound(buffer=buf.tobytes())


class Sounds:
    def __init__(self, enabled):
        self.enabled = enabled and pygame.mixer.get_init() is not None
        self.coin = self.crash = self.power = None
        if self.enabled:
            self.coin = make_sound(1200, 90)
            self.power = make_sound(500, 250, slide=600)
            self.crash = make_sound(140, 450, 0.6, slide=-80)

    def play(self, name):
        snd = getattr(self, name, None)
        if self.enabled and snd:
            snd.play()


# ---------------------------------------------------------------- sprites
class Player(pygame.sprite.Sprite):
    def __init__(self, color):
        super().__init__()
        self.image = pygame.Surface((44, 76), pygame.SRCALPHA)
        draw_car(self.image, color)
        self.rect = self.image.get_rect(center=(lane_center(1), HEIGHT - 110))
        self.slip_until = 0
        self.slip_dir = 0

    def update(self, keys, now):
        speed = 6
        dx = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += speed
        if now < self.slip_until:          # oil: the car slides sideways
            dx = dx // 2 + self.slip_dir * 3
        self.rect.x += dx
        self.rect.left = max(ROAD_LEFT + 2, self.rect.left)
        self.rect.right = min(ROAD_RIGHT - 2, self.rect.right)


def draw_car(surface, color):
    w, h = surface.get_size()
    pygame.draw.rect(surface, color, (4, 0, w - 8, h), border_radius=10)
    pygame.draw.rect(surface, (30, 30, 40), (9, 14, w - 18, 16), border_radius=4)   # windscreen
    pygame.draw.rect(surface, (30, 30, 40), (9, h - 24, w - 18, 12), border_radius=4)
    for y in (8, h - 22):
        pygame.draw.rect(surface, (15, 15, 15), (0, y, 5, 14))
        pygame.draw.rect(surface, (15, 15, 15), (w - 5, y, 5, 14))


class RoadObject(pygame.sprite.Sprite):
    """Anything that scrolls down the road: traffic, hazards, coins, power-ups."""
    kind = "object"

    def __init__(self, image, lane, extra_speed=0.0):
        super().__init__()
        self.image = image
        self.rect = self.image.get_rect(midbottom=(lane_center(lane), -5))
        self.extra_speed = extra_speed
        self.y = float(self.rect.y)

    def update(self, road_speed):
        self.y += road_speed + self.extra_speed
        self.rect.y = int(self.y)
        if self.rect.top > HEIGHT:
            self.kill()


class Traffic(RoadObject):
    kind = "traffic"

    def __init__(self, lane, extra_speed):
        img = pygame.Surface((44, 76), pygame.SRCALPHA)
        draw_car(img, random.choice([(90, 90, 100), (200, 200, 210), (60, 140, 160), (170, 110, 50)]))
        img = pygame.transform.flip(img, False, True)
        super().__init__(img, lane, extra_speed)


class Hazard(RoadObject):
    """oil = slide, pothole/barrier = crash, bump = slow down."""
    kind = "hazard"

    def __init__(self, lane, htype):
        self.htype = htype
        if htype == "oil":
            img = pygame.Surface((70, 40), pygame.SRCALPHA)
            pygame.draw.ellipse(img, (20, 20, 25), img.get_rect())
            pygame.draw.ellipse(img, (70, 60, 110), (10, 8, 30, 14))
        elif htype == "pothole":
            img = pygame.Surface((46, 34), pygame.SRCALPHA)
            pygame.draw.ellipse(img, (35, 30, 25), img.get_rect())
            pygame.draw.ellipse(img, (10, 10, 10), (6, 6, 34, 22))
        elif htype == "bump":
            img = pygame.Surface((LANE_W - 10, 16), pygame.SRCALPHA)
            img.fill((230, 200, 40))
            for x in range(0, img.get_width(), 20):
                pygame.draw.rect(img, (20, 20, 20), (x, 0, 10, 16))
        else:  # barrier
            img = pygame.Surface((LANE_W - 14, 24), pygame.SRCALPHA)
            img.fill((240, 240, 240))
            for x in range(0, img.get_width(), 24):
                pygame.draw.rect(img, (220, 40, 40), (x, 0, 12, 24))
        super().__init__(img, lane)


class MovingBarrier(Hazard):
    """Road event: a barrier that slides across the lanes."""
    def __init__(self, lane):
        super().__init__(lane, "barrier")
        self.htype = "moving"
        self.dir = random.choice([-1, 1])

    def update(self, road_speed):
        self.rect.x += self.dir * 2
        if self.rect.left < ROAD_LEFT or self.rect.right > ROAD_RIGHT:
            self.dir *= -1
        super().update(road_speed)


class NitroStrip(RoadObject):
    """Road event: driving over it gives a free nitro boost."""
    kind = "strip"

    def __init__(self, lane):
        img = pygame.Surface((LANE_W - 10, 60), pygame.SRCALPHA)
        img.fill((30, 120, 220, 170))
        for y in range(5, 60, 18):
            pygame.draw.polygon(img, (200, 240, 255), [(img.get_width() // 2 - 14, y + 12),
                                                         (img.get_width() // 2, y),
                                                         (img.get_width() // 2 + 14, y + 12)], 3)
        super().__init__(img, lane)


class Coin(RoadObject):
    kind = "coin"
    VALUES = [(1, (230, 190, 40), 11, 70), (2, (200, 200, 210), 13, 22), (5, (120, 220, 255), 15, 8)]

    def __init__(self, lane):
        value, color, r, _ = random.choices(self.VALUES, weights=[v[3] for v in self.VALUES])[0]
        self.value = value
        img = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.circle(img, color, (r, r), r)
        pygame.draw.circle(img, (90, 70, 10), (r, r), r, 2)
        f = pygame.font.SysFont("arial", 12, bold=True)
        t = f.render(str(value), True, (40, 30, 0))
        img.blit(t, t.get_rect(center=(r, r)))
        super().__init__(img, lane)


class PowerUp(RoadObject):
    kind = "powerup"
    STYLE = {"nitro": ((40, 140, 255), "N"), "shield": ((60, 200, 120), "S"), "repair": ((240, 150, 40), "R")}

    def __init__(self, lane, ptype, now):
        self.ptype = ptype
        self.born = now
        color, letter = self.STYLE[ptype]
        img = pygame.Surface((36, 36), pygame.SRCALPHA)
        pygame.draw.rect(img, color, img.get_rect(), border_radius=8)
        pygame.draw.rect(img, WHITE, img.get_rect(), 2, border_radius=8)
        f = pygame.font.SysFont("arial", 22, bold=True)
        t = f.render(letter, True, WHITE)
        img.blit(t, t.get_rect(center=(18, 18)))
        super().__init__(img, lane)


# ---------------------------------------------------------------- game
class RacerGame:
    def __init__(self, screen, clock, settings, username):
        self.screen, self.clock = screen, clock
        self.username = username
        self.base_speed, self.spawn_mult, self.track_len = DIFFICULTY[settings["difficulty"]]
        self.sounds = Sounds(settings["sound"])
        self.player = Player(CAR_COLORS[settings["car_color"]])
        self.objects = pygame.sprite.Group()
        self.coins = 0
        self.distance = 0.0        # metres
        self.bonus = 0             # power-up / event bonus points
        self.enemy_speed = 1.5     # extra speed of traffic, grows with coins
        self.active = None         # (type, end_time) of the active power-up
        self.shield = False
        self.slow_until = 0
        self.line_offset = 0
        self.next_spawn = {"traffic": 0, "hazard": 1500, "coin": 0, "powerup": 4000, "event": 6000}

    # --- helpers
    @property
    def progress(self):
        return min(1.0, self.distance / self.track_len)

    @property
    def score(self):
        return self.coins * 10 + int(self.distance) // 10 + self.bonus

    def road_speed(self, now):
        speed = self.base_speed * (1 + 0.6 * self.progress)
        if self.active and self.active[0] == "nitro":
            speed *= 1.7
        if now < self.slow_until:
            speed *= 0.55
        return speed

    def safe_to_spawn(self, sprite):
        """New objects must not appear on top of the player or of each other."""
        zone = sprite.rect.inflate(20, 120)
        if zone.colliderect(self.player.rect.inflate(30, 200)):
            return False
        return not any(zone.colliderect(o.rect) for o in self.objects)

    def try_add(self, sprite):
        if self.safe_to_spawn(sprite):
            self.objects.add(sprite)
            return True
        return False

    def free_lane(self):
        return random.randrange(LANES)

    # --- spawning with difficulty scaling
    def spawn(self, now):
        scale = self.spawn_mult * (1 + 1.5 * self.progress)   # more traffic as you go
        if now >= self.next_spawn["traffic"]:
            self.try_add(Traffic(self.free_lane(), self.enemy_speed))
            self.next_spawn["traffic"] = now + int(random.randint(900, 1600) / scale)
        if now >= self.next_spawn["hazard"]:
            htype = random.choices(["oil", "pothole", "barrier", "bump"], weights=[3, 3, 2, 2])[0]
            self.try_add(Hazard(self.free_lane(), htype))
            self.next_spawn["hazard"] = now + int(random.randint(1600, 2800) / scale)
        if now >= self.next_spawn["coin"]:
            self.try_add(Coin(self.free_lane()))
            self.next_spawn["coin"] = now + random.randint(600, 1100)
        if now >= self.next_spawn["powerup"]:
            if not any(o.kind == "powerup" for o in self.objects):
                self.try_add(PowerUp(self.free_lane(), random.choice(["nitro", "shield", "repair"]), now))
            self.next_spawn["powerup"] = now + random.randint(7000, 11000)
        if now >= self.next_spawn["event"]:
            event = random.choice(["moving", "nitro_strip", "bump"])
            lane = self.free_lane()
            obj = {"moving": MovingBarrier, "nitro_strip": NitroStrip}.get(event)
            self.try_add(obj(lane) if obj else Hazard(lane, "bump"))
            self.next_spawn["event"] = now + random.randint(8000, 13000)

    # --- power-ups
    def activate(self, ptype, now):
        self.sounds.play("power")
        self.bonus += 50
        if ptype == "repair":
            # instant: removes the nearest dangerous object ahead and any slow-down
            ahead = [o for o in self.objects if o.kind in ("hazard", "traffic") and o.rect.bottom < self.player.rect.top]
            if ahead:
                max(ahead, key=lambda o: o.rect.bottom).kill()
            self.slow_until = 0
            self.player.slip_until = 0
            self.active = ("repair", now + 800)   # short on-screen notice only
            self.shield = False
        elif ptype == "nitro":
            self.active = ("nitro", now + NITRO_DURATION)
            self.shield = False
        elif ptype == "shield":
            self.active = ("shield", None)        # lasts until hit
            self.shield = True

    def crash(self, obj):
        """Returns True if the run ends."""
        if self.shield:
            self.shield = False
            self.active = None
            obj.kill()
            self.sounds.play("power")
            return False
        self.sounds.play("crash")
        return True

    # --- collisions
    def handle_collisions(self, now):
        for obj in pygame.sprite.spritecollide(self.player, self.objects, False):
            if obj.kind == "coin":
                self.coins += obj.value
                obj.kill()
                self.sounds.play("coin")
                if self.coins // COINS_PER_SPEEDUP > (self.coins - obj.value) // COINS_PER_SPEEDUP:
                    self.enemy_speed += 0.5
            elif obj.kind == "powerup":
                obj.kill()
                self.activate(obj.ptype, now)
            elif obj.kind == "strip":
                obj.kill()
                self.active = ("nitro", now + NITRO_DURATION)
                self.shield = False
                self.bonus += 20
            elif obj.kind == "traffic":
                if self.crash(obj):
                    return True
            elif obj.kind == "hazard":
                if obj.htype == "oil":
                    self.player.slip_until = now + 1200
                    self.player.slip_dir = random.choice([-1, 1])
                    obj.kill()
                elif obj.htype == "bump":
                    self.slow_until = now + 1500
                    obj.kill()
                elif self.crash(obj):      # pothole, barrier, moving barrier
                    return True
        return False

    # --- drawing
    def draw_road(self, speed):
        self.screen.fill((40, 120, 50))
        pygame.draw.rect(self.screen, (55, 55, 62), (ROAD_LEFT, 0, ROAD_RIGHT - ROAD_LEFT, HEIGHT))
        pygame.draw.line(self.screen, WHITE, (ROAD_LEFT, 0), (ROAD_LEFT, HEIGHT), 4)
        pygame.draw.line(self.screen, WHITE, (ROAD_RIGHT, 0), (ROAD_RIGHT, HEIGHT), 4)
        self.line_offset = (self.line_offset + speed) % 60
        for lane in range(1, LANES):
            x = ROAD_LEFT + lane * LANE_W
            for y in range(-60, HEIGHT, 60):
                pygame.draw.rect(self.screen, (220, 220, 220), (x - 2, y + self.line_offset, 4, 30))
        # finish line when close
        remaining_px = (self.track_len - self.distance) * PIXELS_PER_METRE
        if remaining_px < HEIGHT:
            y = int(self.player.rect.top - remaining_px)
            for i, x in enumerate(range(ROAD_LEFT, ROAD_RIGHT, 20)):
                for row in range(2):
                    c = WHITE if (i + row) % 2 == 0 else (20, 20, 20)
                    pygame.draw.rect(self.screen, c, (x, y + row * 20, 20, 20))

    def draw_hud(self, now):
        panel = pygame.Surface((WIDTH, 70), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 170))
        self.screen.blit(panel, (0, 0))
        draw_text(self.screen, f"Score {self.score}", 20, WHITE, topleft=(10, 8))
        draw_text(self.screen, f"Coins {self.coins}", 20, (230, 190, 40), topleft=(10, 38))
        remaining = max(0, int(self.track_len - self.distance))
        draw_text(self.screen, f"{int(self.distance)} m", 20, WHITE, topleft=(180, 8))
        draw_text(self.screen, f"{remaining} m left", 18, GREY, topleft=(180, 40), bold=False)
        # progress bar
        pygame.draw.rect(self.screen, GREY, (330, 14, 140, 10), 1)
        pygame.draw.rect(self.screen, GREEN, (330, 14, int(140 * self.progress), 10))
        if self.active:
            ptype, end = self.active
            if ptype == "shield":
                text = "SHIELD (until hit)"
            elif ptype == "repair":
                text = "REPAIRED"
            else:
                text = f"NITRO {max(0, end - now) / 1000:.1f}s"
            draw_text(self.screen, text, 18, (120, 220, 255), topleft=(330, 38))
        if self.shield:
            pygame.draw.ellipse(self.screen, (60, 200, 120), self.player.rect.inflate(18, 18), 3)

    # --- main loop
    def run(self, max_frames=None):
        """Plays one race. Returns a result dict."""
        frames = 0
        finished = False
        while True:
            now = pygame.time.get_ticks()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    raise SystemExit
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    return self.result(False)

            # expire timed effects / uncollected power-ups
            if self.active and self.active[1] is not None and now >= self.active[1]:
                self.active = None
            for o in list(self.objects):
                if o.kind == "powerup" and now - o.born > POWERUP_LIFETIME:
                    o.kill()

            speed = self.road_speed(now)
            self.player.update(pygame.key.get_pressed(), now)
            self.spawn(now)
            self.objects.update(speed)
            self.distance += speed / PIXELS_PER_METRE

            if self.handle_collisions(now):
                return self.result(False)
            if self.distance >= self.track_len:
                self.bonus += 500
                finished = True

            self.draw_road(speed)
            for o in self.objects:
                if o.kind == "powerup" and now - o.born > POWERUP_LIFETIME - 1500 and (now // 150) % 2:
                    continue  # blink before timing out
                self.screen.blit(o.image, o.rect)
            self.screen.blit(self.player.image, self.player.rect)
            self.draw_hud(now)
            pygame.display.flip()
            self.clock.tick(FPS)

            frames += 1
            if finished or (max_frames and frames >= max_frames):
                return self.result(finished)

    def result(self, finished):
        return {
            "name": self.username,
            "score": self.score,
            "distance": int(self.distance),
            "coins": self.coins,
            "finished": finished,
        }
