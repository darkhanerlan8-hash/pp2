"""
Practice 11 - Paint
Extends the Paint from Practice 10 (pen, rectangle, circle, eraser, colors).

New tasks:
  1. Draw square
  2. Draw right triangle
  3. Draw equilateral triangle
  4. Draw rhombus
  5. Code is commented

Controls:
  Tools:   P - pen (free drawing), R - rectangle, C - circle, E - eraser,
           S - square, T - right triangle, Q - equilateral triangle, H - rhombus
  Colors:  1 - black, 2 - red, 3 - green, 4 - blue, 5 - yellow, 6 - purple
           or click a color in the palette on the top bar
  Mouse wheel / + / - : change brush size
  Backspace: clear the canvas,  ESC: quit

For all shapes: press the mouse, drag and release.
"""

import math
import sys

import pygame

pygame.init()

WIDTH, HEIGHT = 900, 650
TOOLBAR = 50  # height of the top bar

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Paint")
clock = pygame.time.Clock()
font = pygame.font.SysFont("Verdana", 16)

WHITE = (255, 255, 255)

# Tools that are drawn by dragging the mouse
SHAPES = ("rect", "circle", "square", "right_triangle", "equilateral", "rhombus")
BAR_COLOR = (230, 230, 235)

# 4. Palette for color selection
PALETTE = [
    (0, 0, 0),        # 1 black
    (220, 40, 40),    # 2 red
    (40, 170, 60),    # 3 green
    (40, 90, 220),    # 4 blue
    (245, 200, 30),   # 5 yellow
    (150, 60, 200),   # 6 purple
]

# The canvas keeps everything that is already drawn.
# We draw the preview of a shape on top of it, on the screen only.
canvas = pygame.Surface((WIDTH, HEIGHT - TOOLBAR))
canvas.fill(WHITE)


def palette_rects():
    """Rectangles of the color buttons on the toolbar."""
    return [pygame.Rect(10 + i * 40, 10, 30, 30) for i in range(len(PALETTE))]


def draw_line(surface, color, start, end, width):
    """Smooth line made of circles (same idea as in the nerdparadise example)."""
    dx = end[0] - start[0]
    dy = end[1] - start[1]
    steps = max(abs(dx), abs(dy), 1)
    for i in range(steps + 1):
        x = int(start[0] + dx * i / steps)
        y = int(start[1] + dy * i / steps)
        pygame.draw.circle(surface, color, (x, y), width)


def draw_shape(surface, tool, color, start, end, width):
    """Draw the selected shape from the start point to the end point."""
    x1, y1 = start
    x2, y2 = end
    if tool == "rect":
        # 1. Rectangle: works in any drag direction
        rect = pygame.Rect(min(start[0], end[0]), min(start[1], end[1]),
                           abs(end[0] - start[0]), abs(end[1] - start[1]))
        pygame.draw.rect(surface, color, rect, width)
    elif tool == "circle":
        # 2. Circle: center is the start point, radius is the drag distance
        radius = int(math.hypot(end[0] - start[0], end[1] - start[1]))
        if radius > width:
            pygame.draw.circle(surface, color, start, radius, width)

    elif tool == "square":
        # 1. Square: all sides equal, side = the bigger drag distance
        side = max(abs(x2 - x1), abs(y2 - y1))
        sx = x1 if x2 >= x1 else x1 - side   # grow in the drag direction
        sy = y1 if y2 >= y1 else y1 - side
        pygame.draw.rect(surface, color, (sx, sy, side, side), width)

    elif tool == "right_triangle":
        # 2. Right triangle: the right angle is at the start point,
        #    the two legs go along x and y to the mouse position
        points = [(x1, y1), (x1, y2), (x2, y2)]
        pygame.draw.polygon(surface, color, points, width)

    elif tool == "equilateral":
        # 3. Equilateral triangle: the base is from x1 to x2 on the line y2,
        #    height = side * sqrt(3) / 2, the top points to the start point
        side = x2 - x1
        height = abs(side) * math.sqrt(3) / 2
        direction = -1 if y2 >= y1 else 1      # triangle points up or down
        top = (x1 + side / 2, y2 + direction * height)
        points = [(x1, y2), (x2, y2), top]
        pygame.draw.polygon(surface, color, points, width)

    elif tool == "rhombus":
        # 4. Rhombus: the 4 vertices are the middles of the sides
        #    of the dragged rectangle
        cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
        points = [(cx, y1), (x2, cy), (cx, y2), (x1, cy)]
        pygame.draw.polygon(surface, color, points, width)


def to_canvas(pos):
    """Convert screen coordinates to canvas coordinates."""
    return pos[0], pos[1] - TOOLBAR


def draw_toolbar(tool, color, size):
    pygame.draw.rect(screen, BAR_COLOR, (0, 0, WIDTH, TOOLBAR))
    for rect, c in zip(palette_rects(), PALETTE):
        pygame.draw.rect(screen, c, rect)
        if c == color:  # mark the selected color
            pygame.draw.rect(screen, (0, 0, 0), rect.inflate(6, 6), 2)
    names = {"pen": "Pen", "rect": "Rectangle", "circle": "Circle", "eraser": "Eraser",
             "square": "Square", "right_triangle": "Right triangle",
             "equilateral": "Equilateral triangle", "rhombus": "Rhombus"}
    info = f"Tool: {names[tool]}   Size: {size}   |  P R C E S T Q H - tools, 1-6 - colors"
    screen.blit(font.render(info, True, (0, 0, 0)), (270, 15))


def main():
    tool = "pen"
    color = PALETTE[0]
    size = 4
    drawing = False      # is the mouse button held
    start = None         # where the shape started
    last = None          # last point for the pen / eraser

    while True:
        mouse = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                # Tool selection
                elif event.key == pygame.K_p:
                    tool = "pen"
                elif event.key == pygame.K_r:
                    tool = "rect"
                elif event.key == pygame.K_c:
                    tool = "circle"
                elif event.key == pygame.K_e:
                    tool = "eraser"
                elif event.key == pygame.K_s:
                    tool = "square"
                elif event.key == pygame.K_t:
                    tool = "right_triangle"
                elif event.key == pygame.K_q:
                    tool = "equilateral"
                elif event.key == pygame.K_h:
                    tool = "rhombus"
                # 4. Color selection with number keys
                elif pygame.K_1 <= event.key <= pygame.K_6:
                    color = PALETTE[event.key - pygame.K_1]
                # Brush size
                elif event.key in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
                    size = min(size + 1, 40)
                elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                    size = max(size - 1, 1)
                elif event.key == pygame.K_BACKSPACE:
                    canvas.fill(WHITE)

            if event.type == pygame.MOUSEWHEEL:
                size = max(1, min(40, size + event.y))

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if event.pos[1] < TOOLBAR:
                    # 4. Color selection by clicking the palette
                    for rect, c in zip(palette_rects(), PALETTE):
                        if rect.collidepoint(event.pos):
                            color = c
                else:
                    drawing = True
                    start = to_canvas(event.pos)
                    last = start

            if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and drawing:
                drawing = False
                # Shapes are saved to the canvas when the mouse is released
                if tool in SHAPES:
                    draw_shape(canvas, tool, color, start, to_canvas(event.pos), size)

            if event.type == pygame.MOUSEMOTION and drawing:
                point = to_canvas(event.pos)
                if tool == "pen":
                    draw_line(canvas, color, last, point, size)
                elif tool == "eraser":
                    # 3. Eraser = drawing with the background color
                    draw_line(canvas, WHITE, last, point, size * 3)
                last = point

        # ---------- Draw everything ----------
        screen.blit(canvas, (0, TOOLBAR))

        # Preview of the shape while dragging (not saved yet)
        if drawing and tool in SHAPES:
            preview = screen.subsurface((0, TOOLBAR, WIDTH, HEIGHT - TOOLBAR))
            draw_shape(preview, tool, color, start, to_canvas(mouse), size)

        # Show eraser size
        if tool == "eraser" and mouse[1] > TOOLBAR:
            pygame.draw.circle(screen, (150, 150, 150), mouse, size * 3, 1)

        draw_toolbar(tool, color, size)
        pygame.display.flip()
        clock.tick(120)


if __name__ == "__main__":
    main()
