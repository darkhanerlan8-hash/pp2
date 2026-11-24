"""TSIS 2 - Paint application with extended drawing tools.

Practice 10: rectangle, circle, eraser, colour picker
Practice 11: square, right triangle, equilateral triangle, rhombus
TSIS 2:      pencil, straight line (live preview), 3 brush sizes, flood fill,
             Ctrl+S timestamped save, text tool

Shortcuts
  P pencil   L line   R rectangle   C circle   Q square
  T right triangle   Y equilateral triangle   H rhombus
  E eraser   F fill   X text
  1 / 2 / 3  brush size small (2) / medium (5) / large (10)
  Ctrl+S save PNG    Ctrl+N clear canvas
"""
import pygame
import tools

WIDTH, HEIGHT = 1100, 720
TOOLBAR_H = 110
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
PANEL = (236, 238, 242)
SELECTED = (70, 130, 220)
TEXT_DARK = (40, 40, 40)

PALETTE = [
    (0, 0, 0), (127, 127, 127), (255, 255, 255), (237, 28, 36), (255, 127, 39),
    (255, 242, 0), (34, 177, 76), (0, 162, 232), (63, 72, 204), (163, 73, 164),
    (185, 122, 87), (255, 174, 201),
]

# (tool id, button label, shortcut key)
TOOLS = [
    ("pencil", "Pencil", pygame.K_p),
    ("line", "Line", pygame.K_l),
    ("rect", "Rect", pygame.K_r),
    ("circle", "Circle", pygame.K_c),
    ("square", "Square", pygame.K_q),
    ("right_tri", "R-Tri", pygame.K_t),
    ("eq_tri", "Eq-Tri", pygame.K_y),
    ("rhombus", "Rhombus", pygame.K_h),
    ("eraser", "Eraser", pygame.K_e),
    ("fill", "Fill", pygame.K_f),
    ("text", "Text", pygame.K_x),
]
SIZE_KEYS = {pygame.K_1: 1, pygame.K_2: 2, pygame.K_3: 3}


class Button:
    def __init__(self, rect, label, value):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.value = value


class PaintApp:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Paint - TSIS 2")
        self.clock = pygame.time.Clock()
        self.ui_font = pygame.font.SysFont("Arial", 15, bold=True)
        self.status_font = pygame.font.SysFont("Arial", 14)
        self.text_font = pygame.font.SysFont("Arial", 28)

        # Everything that is drawn permanently lives on this surface.
        self.canvas = pygame.Surface((WIDTH, HEIGHT - TOOLBAR_H))
        self.canvas.fill(WHITE)

        self.tool = "pencil"
        self.color = BLACK
        self.size_level = 2                     # medium by default
        self.drawing = False
        self.start = None                       # drag start (canvas coords)
        self.last = None                        # last pencil point
        self.text_pos = None                    # active text cursor
        self.text_buffer = ""
        self.message = "Ready"

        self.tool_buttons, self.size_buttons, self.color_buttons = self.build_toolbar()

    # ------------------------------------------------------------ helpers
    @property
    def brush(self):
        return tools.BRUSH_SIZES[self.size_level]

    def build_toolbar(self):
        tool_buttons = []
        x = 10
        for tool_id, label, _ in TOOLS:
            w = self.ui_font.size(label)[0] + 18
            tool_buttons.append(Button((x, 10, w, 36), label, tool_id))
            x += w + 6
        size_buttons = []
        x = 10
        for level, px in tools.BRUSH_SIZES.items():
            size_buttons.append(Button((x, 58, 74, 36), f"{level}: {px}px", level))
            x += 80
        color_buttons = []
        x = 270
        for c in PALETTE:
            color_buttons.append(Button((x, 60, 32, 32), "", c))
            x += 38
        return tool_buttons, size_buttons, color_buttons

    @staticmethod
    def to_canvas(pos):
        return pos[0], pos[1] - TOOLBAR_H

    def set_tool(self, tool_id):
        self.cancel_text()
        self.tool = tool_id
        self.message = f"Tool: {tool_id}"

    def stroke_color(self):
        return WHITE if self.tool == "eraser" else self.color

    # ------------------------------------------------------------ text tool
    def cancel_text(self):
        self.text_pos = None
        self.text_buffer = ""

    def commit_text(self):
        if self.text_pos and self.text_buffer:
            rendered = self.text_font.render(self.text_buffer, True, self.color)
            self.canvas.blit(rendered, self.text_pos)
            self.message = "Text placed"
        self.cancel_text()

    # ------------------------------------------------------------ events
    def handle_toolbar_click(self, pos):
        for b in self.tool_buttons:
            if b.rect.collidepoint(pos):
                self.set_tool(b.value)
                return
        for b in self.size_buttons:
            if b.rect.collidepoint(pos):
                self.size_level = b.value
                self.message = f"Brush size: {self.brush}px"
                return
        for b in self.color_buttons:
            if b.rect.collidepoint(pos):
                self.color = b.value
                return

    def handle_keydown(self, event):
        ctrl = event.mod & pygame.KMOD_CTRL

        if ctrl and event.key == pygame.K_s:
            self.commit_text()
            name = tools.save_canvas(self.canvas)
            self.message = f"Saved {name}"
            return
        if ctrl and event.key == pygame.K_n:
            self.cancel_text()
            self.canvas.fill(WHITE)
            self.message = "Canvas cleared"
            return

        # While typing, keys go to the text tool instead of the shortcuts.
        if self.text_pos is not None:
            if event.key == pygame.K_RETURN or event.key == pygame.K_KP_ENTER:
                self.commit_text()
            elif event.key == pygame.K_ESCAPE:
                self.cancel_text()
                self.message = "Text cancelled"
            elif event.key == pygame.K_BACKSPACE:
                self.text_buffer = self.text_buffer[:-1]
            return  # printable characters arrive via TEXTINPUT

        if event.key in SIZE_KEYS:
            self.size_level = SIZE_KEYS[event.key]
            self.message = f"Brush size: {self.brush}px"
            return
        for tool_id, _, key in TOOLS:
            if event.key == key:
                self.set_tool(tool_id)
                return

    def handle_mouse_down(self, pos):
        if pos[1] < TOOLBAR_H:
            self.handle_toolbar_click(pos)
            return
        cpos = self.to_canvas(pos)

        if self.tool == "fill":
            tools.flood_fill(self.canvas, cpos, self.color)
            self.message = "Filled"
        elif self.tool == "text":
            self.commit_text()          # clicking elsewhere confirms the previous text
            self.text_pos = cpos
            self.text_buffer = ""
            self.message = "Type text - Enter to confirm, Esc to cancel"
        else:
            self.drawing = True
            self.start = self.last = cpos
            if self.tool in ("pencil", "eraser"):
                pygame.draw.circle(self.canvas, self.stroke_color(), cpos, max(self.brush // 2, 1))

    def handle_mouse_motion(self, pos):
        if not self.drawing:
            return
        cpos = self.to_canvas(pos)
        if self.tool in ("pencil", "eraser"):
            # connect consecutive mouse positions so fast strokes have no gaps
            tools.draw_line(self.canvas, self.stroke_color(), self.last, cpos, self.brush)
            self.last = cpos

    def handle_mouse_up(self, pos):
        if not self.drawing:
            return
        cpos = self.to_canvas(pos)
        if self.tool in tools.SHAPES:
            tools.SHAPES[self.tool](self.canvas, self.color, self.start, cpos, self.brush)
        self.drawing = False
        self.start = self.last = None

    # ------------------------------------------------------------ drawing
    def draw_toolbar(self):
        pygame.draw.rect(self.screen, PANEL, (0, 0, WIDTH, TOOLBAR_H))
        pygame.draw.line(self.screen, (200, 200, 205), (0, TOOLBAR_H - 1), (WIDTH, TOOLBAR_H - 1))
        for b in self.tool_buttons:
            active = b.value == self.tool
            pygame.draw.rect(self.screen, SELECTED if active else WHITE, b.rect, border_radius=6)
            pygame.draw.rect(self.screen, (180, 180, 190), b.rect, 1, border_radius=6)
            label = self.ui_font.render(b.label, True, WHITE if active else TEXT_DARK)
            self.screen.blit(label, label.get_rect(center=b.rect.center))
        for b in self.size_buttons:
            active = b.value == self.size_level
            pygame.draw.rect(self.screen, SELECTED if active else WHITE, b.rect, border_radius=6)
            pygame.draw.rect(self.screen, (180, 180, 190), b.rect, 1, border_radius=6)
            label = self.ui_font.render(b.label, True, WHITE if active else TEXT_DARK)
            self.screen.blit(label, label.get_rect(center=b.rect.center))
        for b in self.color_buttons:
            pygame.draw.rect(self.screen, b.value, b.rect, border_radius=4)
            border = SELECTED if b.value == self.color else (150, 150, 150)
            pygame.draw.rect(self.screen, border, b.rect, 3 if b.value == self.color else 1, border_radius=4)
        # current colour + status
        pygame.draw.rect(self.screen, self.color, (WIDTH - 150, 58, 36, 36), border_radius=4)
        pygame.draw.rect(self.screen, BLACK, (WIDTH - 150, 58, 36, 36), 1, border_radius=4)
        status = self.status_font.render(self.message, True, TEXT_DARK)
        self.screen.blit(status, (WIDTH - 105, 68))

    def draw_previews(self):
        """Live previews are drawn on the screen only, never on the canvas."""
        mouse = pygame.mouse.get_pos()
        if self.drawing and self.tool in tools.SHAPES and mouse[1] >= TOOLBAR_H:
            preview = self.screen.subsurface((0, TOOLBAR_H, WIDTH, HEIGHT - TOOLBAR_H))
            tools.SHAPES[self.tool](preview, self.color, self.start, self.to_canvas(mouse), self.brush)
        if self.text_pos is not None:
            x, y = self.text_pos[0], self.text_pos[1] + TOOLBAR_H
            rendered = self.text_font.render(self.text_buffer, True, self.color)
            self.screen.blit(rendered, (x, y))
            if (pygame.time.get_ticks() // 500) % 2 == 0:     # blinking cursor
                cx = x + rendered.get_width() + 1
                pygame.draw.line(self.screen, self.color, (cx, y + 2), (cx, y + self.text_font.get_height() - 2), 2)

    def render(self):
        self.screen.blit(self.canvas, (0, TOOLBAR_H))
        self.draw_previews()
        self.draw_toolbar()
        pygame.display.flip()

    # ------------------------------------------------------------ main loop
    def run(self):
        pygame.key.start_text_input()
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    self.handle_keydown(event)
                elif event.type == pygame.TEXTINPUT and self.text_pos is not None:
                    self.text_buffer += event.text
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.handle_mouse_down(event.pos)
                elif event.type == pygame.MOUSEMOTION:
                    self.handle_mouse_motion(event.pos)
                elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                    self.handle_mouse_up(event.pos)
            self.render()
            self.clock.tick(60)
        pygame.quit()


if __name__ == "__main__":
    PaintApp().run()
