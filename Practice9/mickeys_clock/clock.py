"""Clock logic for Mickey's Clock: time -> angles, hand rotation and drawing."""
import math
import os
import datetime
import pygame

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
HAND_IMAGE = os.path.join(BASE_DIR, "images", "mickey_hand.png")


def time_to_angles(now):
    """Return (minute_angle, second_angle) in degrees, clockwise from 12 o'clock.

    Seconds are clamped to 59 so a leap second (60) never overshoots the dial.
    """
    seconds = min(now.second, 59)
    minute_angle = (now.minute + seconds / 60) * 6   # 360 / 60 = 6 degrees per minute
    second_angle = seconds * 6                        # 6 degrees per second
    return minute_angle, second_angle


def rotate_around_center(image, angle, center):
    """Rotate `image` clockwise by `angle` degrees around its centre.

    pygame.transform.rotate turns counter-clockwise, so the angle is negated.
    The rotated image grows, so it is re-centred on `center`
    (see https://stackoverflow.com/a/54714144).
    """
    rotated = pygame.transform.rotate(image, -angle)
    rect = rotated.get_rect(center=center)
    return rotated, rect


class MickeyClock:
    def __init__(self, center, radius):
        self.center = center
        self.radius = radius
        hand = pygame.image.load(HAND_IMAGE).convert_alpha()
        # Right hand = minutes (longer), left hand = seconds (shorter, mirrored).
        self.minute_hand = pygame.transform.smoothscale(hand, (70, int(radius * 1.8)))
        sec = pygame.transform.flip(hand, True, False)
        self.second_hand = pygame.transform.smoothscale(sec, (60, int(radius * 1.5)))
        self.font = pygame.font.SysFont("Arial", 40, bold=True)
        self.small = pygame.font.SysFont("Arial", 22, bold=True)

    def draw_face(self, surface):
        cx, cy = self.center
        pygame.draw.circle(surface, (255, 236, 179), self.center, self.radius)
        pygame.draw.circle(surface, (40, 40, 40), self.center, self.radius, 6)
        for i in range(60):
            a = math.radians(i * 6)
            outer = (cx + math.sin(a) * (self.radius - 10), cy - math.cos(a) * (self.radius - 10))
            length = 22 if i % 5 == 0 else 10
            inner = (cx + math.sin(a) * (self.radius - 10 - length), cy - math.cos(a) * (self.radius - 10 - length))
            pygame.draw.line(surface, (40, 40, 40), inner, outer, 4 if i % 5 == 0 else 2)
        # minute labels every 5 minutes
        for m in range(0, 60, 5):
            a = math.radians(m * 6)
            pos = (cx + math.sin(a) * (self.radius - 55), cy - math.cos(a) * (self.radius - 55))
            label = self.small.render(f"{m:02d}", True, (60, 60, 60))
            surface.blit(label, label.get_rect(center=pos))

    def draw(self, surface, now=None):
        now = now or datetime.datetime.now()
        minute_angle, second_angle = time_to_angles(now)
        self.draw_face(surface)

        img, rect = rotate_around_center(self.minute_hand, minute_angle, self.center)
        surface.blit(img, rect)
        img, rect = rotate_around_center(self.second_hand, second_angle, self.center)
        surface.blit(img, rect)
        pygame.draw.circle(surface, (20, 20, 20), self.center, 14)

        # digital read-out (minutes:seconds)
        text = self.font.render(now.strftime("%M:%S"), True, (30, 30, 30))
        surface.blit(text, text.get_rect(center=(self.center[0], self.center[1] + self.radius + 40)))
