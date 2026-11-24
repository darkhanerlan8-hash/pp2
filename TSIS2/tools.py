"""Drawing helpers for the Paint app: shapes (Practice 10-11), flood fill, saving."""
import math
import datetime
import pygame

# Brush sizes (TSIS 2, task 3.2)
BRUSH_SIZES = {1: 2, 2: 5, 3: 10}   # key -> thickness in px


def normalized_rect(start, end):
    """Rectangle between two points, whatever direction the user dragged."""
    x1, y1 = start
    x2, y2 = end
    return pygame.Rect(min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1))


# ---------------------------------------------------------------- shapes
def draw_line(surface, color, start, end, width):
    pygame.draw.line(surface, color, start, end, width)
    # round caps so thick lines look smooth
    r = width // 2
    if r > 1:
        pygame.draw.circle(surface, color, start, r)
        pygame.draw.circle(surface, color, end, r)


def draw_rect(surface, color, start, end, width):
    pygame.draw.rect(surface, color, normalized_rect(start, end), width)


def draw_circle(surface, color, start, end, width):
    """Circle centred at the start point; the drag distance is the radius."""
    radius = int(math.dist(start, end))
    if radius > 0:
        pygame.draw.circle(surface, color, start, radius, min(width, radius))


def draw_square(surface, color, start, end, width):
    """Square whose side is the larger of the two drag distances."""
    side = max(abs(end[0] - start[0]), abs(end[1] - start[1]))
    x = start[0] if end[0] >= start[0] else start[0] - side
    y = start[1] if end[1] >= start[1] else start[1] - side
    pygame.draw.rect(surface, color, (x, y, side, side), width)


def right_triangle_points(start, end):
    """Right angle at the bottom-left corner of the dragged box."""
    r = normalized_rect(start, end)
    return [(r.left, r.top), (r.left, r.bottom), (r.right, r.bottom)]


def equilateral_triangle_points(start, end):
    """Equilateral triangle whose base is the drag width, apex pointing up."""
    r = normalized_rect(start, end)
    side = r.width
    height = side * math.sqrt(3) / 2
    base_y = r.bottom
    return [(r.left, base_y), (r.right, base_y), (r.left + side / 2, base_y - height)]


def rhombus_points(start, end):
    r = normalized_rect(start, end)
    return [(r.centerx, r.top), (r.right, r.centery), (r.centerx, r.bottom), (r.left, r.centery)]


def _polygon(points_fn):
    def draw(surface, color, start, end, width):
        pts = points_fn(start, end)
        if len({tuple(map(int, p)) for p in pts}) >= 3:
            pygame.draw.polygon(surface, color, pts, width)
    return draw


SHAPES = {
    "line": draw_line,
    "rect": draw_rect,
    "circle": draw_circle,
    "square": draw_square,
    "right_tri": _polygon(right_triangle_points),
    "eq_tri": _polygon(equilateral_triangle_points),
    "rhombus": _polygon(rhombus_points),
}


# ---------------------------------------------------------------- flood fill
def flood_fill(surface, pos, new_color):
    """Fill the region around `pos` that has exactly the clicked colour.

    Uses get_at / set_at on the canvas (TSIS 2, task 3.3) with an explicit
    stack instead of recursion, so large areas don't hit the recursion limit.
    """
    w, h = surface.get_size()
    x, y = pos
    if not (0 <= x < w and 0 <= y < h):
        return
    target = surface.get_at((x, y))
    new_color = pygame.Color(new_color)
    if target == new_color:
        return

    surface.lock()
    stack = [(x, y)]
    while stack:
        x, y = stack.pop()
        # walk left to the edge of the region on this row
        while x > 0 and surface.get_at((x - 1, y)) == target:
            x -= 1
        span_up = span_down = False
        while x < w and surface.get_at((x, y)) == target:
            surface.set_at((x, y), new_color)
            if y > 0:
                above = surface.get_at((x, y - 1)) == target
                if above and not span_up:
                    stack.append((x, y - 1))
                span_up = above
            if y < h - 1:
                below = surface.get_at((x, y + 1)) == target
                if below and not span_down:
                    stack.append((x, y + 1))
                span_down = below
            x += 1
    surface.unlock()


# ---------------------------------------------------------------- saving
def save_canvas(surface, prefix="canvas"):
    """Save as PNG with a timestamp so saves never overwrite each other (task 3.4)."""
    stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
    filename = f"{prefix}_{stamp}.png"
    pygame.image.save(surface, filename)
    return filename
