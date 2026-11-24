"""Ball class for the Moving Ball game."""
import pygame

RED = (255, 0, 0)


class Ball:
    """A red ball that moves in fixed steps and never leaves the screen."""

    def __init__(self, x, y, radius=25, step=20, color=RED):
        self.x = x
        self.y = y
        self.radius = radius
        self.step = step
        self.color = color

    def move(self, dx, dy, screen_w, screen_h):
        """Move by (dx, dy) steps. A move that would leave the screen is ignored."""
        new_x = self.x + dx * self.step
        new_y = self.y + dy * self.step
        inside_x = self.radius <= new_x <= screen_w - self.radius
        inside_y = self.radius <= new_y <= screen_h - self.radius
        if inside_x and inside_y:
            self.x, self.y = new_x, new_y
            return True
        return False  # ignored: would go off-screen

    def draw(self, surface):
        pygame.draw.circle(surface, self.color, (self.x, self.y), self.radius)
