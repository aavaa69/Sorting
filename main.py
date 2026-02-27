"""
Sorting Algorithm Visualizer
=============================
Pygame-based visualizer with Apple Glass UI design.
Menu screen for algorithm & size selection, visualization screen with
animated bar chart, real-time stats, and playback controls.
"""

import pygame
import sys
import random
import math
import time
from sorting_algorithms import ALGORITHMS

# ═══════════════════════════════════════════════
#  CONSTANTS & THEME
# ═══════════════════════════════════════════════
WIDTH, HEIGHT = 1200, 750
FPS = 60

# Apple-inspired dark palette
BG_DARK        = (18, 18, 22)
BG_PANEL       = (30, 30, 38, 180)       # translucent glass panel
BG_PANEL_HOVER = (45, 45, 58, 200)
GLASS_BORDER   = (255, 255, 255, 30)
GLASS_HIGHLIGHT= (255, 255, 255, 12)

TEXT_PRIMARY    = (245, 245, 247)
TEXT_SECONDARY  = (142, 142, 147)
TEXT_TERTIARY   = (99, 99, 102)

# Accent colors (Apple-style vibrant)
ACCENT_BLUE    = (10, 132, 255)
ACCENT_GREEN   = (48, 209, 88)
ACCENT_ORANGE  = (255, 159, 10)
ACCENT_RED     = (255, 69, 58)
ACCENT_PURPLE  = (175, 82, 222)
ACCENT_TEAL    = (100, 210, 255)
ACCENT_PINK    = (255, 55, 95)
ACCENT_YELLOW  = (255, 214, 10)

# Visualization color keys
COLOR_MAP = {
    'compare':    ACCENT_BLUE,
    'swap':       ACCENT_ORANGE,
    'pivot':      ACCENT_PURPLE,
    'min':        ACCENT_TEAL,
    'active':     ACCENT_GREEN,
    'eliminated': ACCENT_RED,
    'sorted':     ACCENT_GREEN,
    'default':    (120, 130, 160),
}

# Size presets
SIZE_OPTIONS = [10, 25, 50, 100, 200]
# Bogo sort max
BOGO_MAX_SIZE = 10

ALGO_NAMES = list(ALGORITHMS.keys())

# Speed levels (steps per frame)
SPEED_LEVELS = [1, 2, 5, 10, 25, 50]
SPEED_LABELS = ["1×", "2×", "5×", "10×", "25×", "50×"]


# ═══════════════════════════════════════════════
#  HELPER FUNCTIONS
# ═══════════════════════════════════════════════
def draw_rounded_rect(surface, color, rect, radius=16, border=0, border_color=None):
    """Draw a rounded rectangle with optional glass-like border."""
    x, y, w, h = rect
    # Main fill
    if len(color) == 4:
        s = pygame.Surface((w, h), pygame.SRCALPHA)
        pygame.draw.rect(s, color, (0, 0, w, h), border_radius=radius)
        surface.blit(s, (x, y))
    else:
        pygame.draw.rect(surface, color, rect, border_radius=radius)

    # Border
    if border > 0 and border_color:
        if len(border_color) == 4:
            s = pygame.Surface((w, h), pygame.SRCALPHA)
            pygame.draw.rect(s, border_color, (0, 0, w, h), width=border, border_radius=radius)
            surface.blit(s, (x, y))
        else:
            pygame.draw.rect(surface, border_color, rect, width=border, border_radius=radius)


def draw_glass_panel(surface, rect, selected=False, hovered=False):
    """Draw an Apple-style glass panel."""
    x, y, w, h = rect
    if selected:
        bg = (*ACCENT_BLUE, 60)
        border = (*ACCENT_BLUE, 120)
    elif hovered:
        bg = BG_PANEL_HOVER
        border = (255, 255, 255, 50)
    else:
        bg = BG_PANEL
        border = GLASS_BORDER

    draw_rounded_rect(surface, bg, rect, radius=14, border=1, border_color=border)

    # Top highlight (glass reflection)
    hl_surf = pygame.Surface((w - 4, h // 3), pygame.SRCALPHA)
    pygame.draw.rect(hl_surf, GLASS_HIGHLIGHT, (0, 0, w - 4, h // 3), border_radius=12)
    surface.blit(hl_surf, (x + 2, y + 2))


def draw_text(surface, text, pos, font, color=TEXT_PRIMARY, center=False):
    """Render text with optional centering."""
    rendered = font.render(text, True, color)
    rect = rendered.get_rect()
    if center:
        rect.center = pos
    else:
        rect.topleft = pos
    surface.blit(rendered, rect)
    return rect


def lerp_color(c1, c2, t):
    """Linear interpolation between two RGB colors."""
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def generate_array(size):
    """Generate a shuffled array from 1 to size."""
    arr = list(range(1, size + 1))
    random.shuffle(arr)
    return arr


# ═══════════════════════════════════════════════
#  MENU SCREEN
# ═══════════════════════════════════════════════
class MenuScreen:
    def __init__(self, screen, fonts):
        self.screen = screen
        self.fonts = fonts
        self.selected_algo = 0
        self.selected_size = 1  # default 25
        self.hovered_algo = -1
        self.hovered_size = -1
        self.hovered_start = False
        self.start_clicked = False

        # Layout
        self.algo_rects = []
        self.size_rects = []
        self.start_rect = None
        self._build_layout()

    def _build_layout(self):
        # Algorithm buttons: 2 columns x 4 rows
        cols, rows = 2, 4
        btn_w, btn_h = 240, 52
        gap = 12
        start_x = WIDTH // 2 - (cols * btn_w + (cols - 1) * gap) // 2
        start_y = 190

        self.algo_rects = []
        for i, name in enumerate(ALGO_NAMES):
            col = i % cols
            row = i // cols
            x = start_x + col * (btn_w + gap)
            y = start_y + row * (btn_h + gap)
            self.algo_rects.append(pygame.Rect(x, y, btn_w, btn_h))

        # Size buttons: horizontal row
        size_btn_w, size_btn_h = 80, 46
        size_gap = 14
        total_w = len(SIZE_OPTIONS) * size_btn_w + (len(SIZE_OPTIONS) - 1) * size_gap
        sx = WIDTH // 2 - total_w // 2
        sy = 475

        self.size_rects = []
        for i in range(len(SIZE_OPTIONS)):
            self.size_rects.append(pygame.Rect(sx + i * (size_btn_w + size_gap), sy, size_btn_w, size_btn_h))

        # Start button
        self.start_rect = pygame.Rect(WIDTH // 2 - 140, 590, 280, 58)

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            mx, my = event.pos
            self.hovered_algo = -1
            self.hovered_size = -1
            self.hovered_start = False
            for i, r in enumerate(self.algo_rects):
                if r.collidepoint(mx, my):
                    self.hovered_algo = i
            for i, r in enumerate(self.size_rects):
                if r.collidepoint(mx, my):
                    self.hovered_size = i
            if self.start_rect and self.start_rect.collidepoint(mx, my):
                self.hovered_start = True

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            for i, r in enumerate(self.algo_rects):
                if r.collidepoint(mx, my):
                    self.selected_algo = i
                    # Clamp size for Bogo Sort
                    if ALGO_NAMES[i] == "Bogo Sort" and SIZE_OPTIONS[self.selected_size] > BOGO_MAX_SIZE:
                        self.selected_size = 0  # reset to 10
            for i, r in enumerate(self.size_rects):
                if r.collidepoint(mx, my):
                    # Don't allow large sizes for Bogo Sort
                    if ALGO_NAMES[self.selected_algo] == "Bogo Sort" and SIZE_OPTIONS[i] > BOGO_MAX_SIZE:
                        continue
                    self.selected_size = i
            if self.start_rect.collidepoint(mx, my):
                self.start_clicked = True

    def draw(self):
        self.screen.fill(BG_DARK)

        # Background subtle gradient orbs (glass effect)
        self._draw_bg_orbs()

        # Title
        draw_text(self.screen, "Sorting Visualizer", (WIDTH // 2, 55),
                  self.fonts['title'], TEXT_PRIMARY, center=True)
        draw_text(self.screen, "Choose an algorithm and array size",
                  (WIDTH // 2, 100), self.fonts['subtitle'], TEXT_SECONDARY, center=True)

        # Section label: Algorithms
        draw_text(self.screen, "ALGORITHM", (WIDTH // 2, 165),
                  self.fonts['label'], TEXT_TERTIARY, center=True)

        # Algorithm buttons
        for i, (name, rect) in enumerate(zip(ALGO_NAMES, self.algo_rects)):
            selected = (i == self.selected_algo)
            hovered = (i == self.hovered_algo)
            draw_glass_panel(self.screen, rect, selected=selected, hovered=hovered)

            # Icon indicator
            if selected:
                pygame.draw.circle(self.screen, ACCENT_BLUE, (rect.x + 22, rect.centery), 5)

            color = TEXT_PRIMARY if selected else TEXT_SECONDARY
            draw_text(self.screen, name, (rect.centerx + (8 if selected else 0), rect.centery),
                      self.fonts['button'], color, center=True)

        # Section label: Size
        draw_text(self.screen, "ARRAY SIZE", (WIDTH // 2, 450),
                  self.fonts['label'], TEXT_TERTIARY, center=True)

        # Size warning for Bogo Sort
        if ALGO_NAMES[self.selected_algo] == "Bogo Sort":
            draw_text(self.screen, f"(max {BOGO_MAX_SIZE} for Bogo Sort)",
                      (WIDTH // 2, 540), self.fonts['small'], ACCENT_ORANGE, center=True)

        # Size buttons
        for i, (size, rect) in enumerate(zip(SIZE_OPTIONS, self.size_rects)):
            selected = (i == self.selected_size)
            hovered = (i == self.hovered_size)
            disabled = (ALGO_NAMES[self.selected_algo] == "Bogo Sort" and size > BOGO_MAX_SIZE)

            if disabled:
                draw_rounded_rect(self.screen, (30, 30, 38, 80), rect, radius=12)
                draw_text(self.screen, str(size), rect.center,
                          self.fonts['button'], TEXT_TERTIARY, center=True)
            else:
                draw_glass_panel(self.screen, rect, selected=selected, hovered=hovered)
                color = TEXT_PRIMARY if selected else TEXT_SECONDARY
                draw_text(self.screen, str(size), rect.center,
                          self.fonts['button'], color, center=True)

        # Start button
        if self.hovered_start:
            draw_rounded_rect(self.screen, (*ACCENT_BLUE, 220),
                              self.start_rect, radius=16)
        else:
            draw_rounded_rect(self.screen, ACCENT_BLUE, self.start_rect, radius=16)
        # Subtle glow
        glow = pygame.Surface((self.start_rect.w + 20, self.start_rect.h + 20), pygame.SRCALPHA)
        pygame.draw.rect(glow, (*ACCENT_BLUE, 30), glow.get_rect(), border_radius=20)
        self.screen.blit(glow, (self.start_rect.x - 10, self.start_rect.y - 10))

        draw_text(self.screen, "Start Sorting", self.start_rect.center,
                  self.fonts['button_lg'], TEXT_PRIMARY, center=True)

        # Footer
        draw_text(self.screen, "Press ESC at any time to quit",
                  (WIDTH // 2, HEIGHT - 35), self.fonts['small'], TEXT_TERTIARY, center=True)

    def _draw_bg_orbs(self):
        """Subtle blurred gradient orbs for depth."""
        t = pygame.time.get_ticks() / 3000.0
        orbs = [
            (int(350 + 80 * math.sin(t)), int(300 + 60 * math.cos(t * 0.7)),
             220, (*ACCENT_BLUE[:3], 12)),
            (int(850 + 60 * math.cos(t * 1.3)), int(400 + 80 * math.sin(t * 0.5)),
             180, (*ACCENT_PURPLE[:3], 10)),
            (int(600 + 100 * math.sin(t * 0.9)), int(200 + 40 * math.cos(t * 1.1)),
             160, (*ACCENT_TEAL[:3], 8)),
        ]
        for ox, oy, radius, color in orbs:
            orb_surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            for r in range(radius, 0, -2):
                alpha = int(color[3] * (r / radius))
                pygame.draw.circle(orb_surf, (*color[:3], alpha), (radius, radius), r)
            self.screen.blit(orb_surf, (ox - radius, oy - radius))

    def get_selection(self):
        """Return (algorithm_name, array_size) if start was clicked."""
        if self.start_clicked:
            self.start_clicked = False
            return ALGO_NAMES[self.selected_algo], SIZE_OPTIONS[self.selected_size]
        return None


# ═══════════════════════════════════════════════
#  VISUALIZATION SCREEN
# ═══════════════════════════════════════════════
class VisualizerScreen:
    def __init__(self, screen, fonts, algo_name, size):
        self.screen = screen
        self.fonts = fonts
        self.algo_name = algo_name
        self.size = size
        self.array = generate_array(size)
        self.original_array = list(self.array)

        # Algorithm generator
        algo_func = ALGORITHMS[algo_name]
        self.generator = algo_func(list(self.array))

        # State
        self.current_array = list(self.array)
        self.comparisons = 0
        self.swaps = 0
        self.highlighted = {}
        self.sorted_indices = set()
        self.label = ""
        self.done = False
        self.paused = False
        self.speed_idx = 2  # default 5×
        self.back_to_menu = False

        # Timing
        self.start_time = time.time()
        self.elapsed = 0.0
        self.pause_start = None
        self.total_paused = 0.0

        # UI rects
        self.bar_area = pygame.Rect(50, 130, WIDTH - 100, HEIGHT - 280)

        # Control buttons
        btn_y = HEIGHT - 100
        btn_h = 44
        btn_gap = 14
        self.btn_pause = pygame.Rect(WIDTH // 2 - 200, btn_y, 120, btn_h)
        self.btn_reset = pygame.Rect(WIDTH // 2 - 60, btn_y, 120, btn_h)
        self.btn_back  = pygame.Rect(WIDTH // 2 + 80, btn_y, 120, btn_h)

        # Speed buttons
        self.speed_minus = pygame.Rect(WIDTH // 2 - 200, btn_y - 55, 44, 36)
        self.speed_plus  = pygame.Rect(WIDTH // 2 + 156, btn_y - 55, 44, 36)
        self.speed_bar_rect = pygame.Rect(WIDTH // 2 - 148, btn_y - 55, 296, 36)

        # Hover states
        self.hovered = None

        # Completion animation
        self.completion_sweep = -1

    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            mx, my = event.pos
            self.hovered = None
            for name, rect in [('pause', self.btn_pause), ('reset', self.btn_reset),
                                ('back', self.btn_back), ('speed-', self.speed_minus),
                                ('speed+', self.speed_plus)]:
                if rect.collidepoint(mx, my):
                    self.hovered = name

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mx, my = event.pos
            if self.btn_pause.collidepoint(mx, my):
                self._toggle_pause()
            elif self.btn_reset.collidepoint(mx, my):
                self._reset()
            elif self.btn_back.collidepoint(mx, my):
                self.back_to_menu = True
            elif self.speed_minus.collidepoint(mx, my):
                self.speed_idx = max(0, self.speed_idx - 1)
            elif self.speed_plus.collidepoint(mx, my):
                self.speed_idx = min(len(SPEED_LEVELS) - 1, self.speed_idx + 1)

        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                self._toggle_pause()
            elif event.key == pygame.K_r:
                self._reset()
            elif event.key == pygame.K_BACKSPACE:
                self.back_to_menu = True
            elif event.key == pygame.K_LEFT:
                self.speed_idx = max(0, self.speed_idx - 1)
            elif event.key == pygame.K_RIGHT:
                self.speed_idx = min(len(SPEED_LEVELS) - 1, self.speed_idx + 1)

    def _toggle_pause(self):
        if self.done:
            return
        self.paused = not self.paused
        if self.paused:
            self.pause_start = time.time()
        else:
            if self.pause_start:
                self.total_paused += time.time() - self.pause_start
                self.pause_start = None

    def _reset(self):
        self.array = generate_array(self.size)
        self.original_array = list(self.array)
        algo_func = ALGORITHMS[self.algo_name]
        self.generator = algo_func(list(self.array))
        self.current_array = list(self.array)
        self.comparisons = 0
        self.swaps = 0
        self.highlighted = {}
        self.sorted_indices = set()
        self.label = ""
        self.done = False
        self.paused = False
        self.start_time = time.time()
        self.elapsed = 0.0
        self.pause_start = None
        self.total_paused = 0.0
        self.completion_sweep = -1

    def update(self):
        if self.done or self.paused:
            if self.done and self.completion_sweep >= 0:
                self.completion_sweep += 0.8
            return

        # Update elapsed time
        self.elapsed = time.time() - self.start_time - self.total_paused

        steps = SPEED_LEVELS[self.speed_idx]
        for _ in range(steps):
            try:
                state = next(self.generator)
                self.current_array = list(state[0])
                self.comparisons = state[1]
                self.swaps = state[2]
                self.highlighted = dict(state[3])
                self.sorted_indices = set(state[4])
                self.label = state[5]
            except StopIteration:
                self.done = True
                self.sorted_indices = set(range(len(self.current_array)))
                self.highlighted = {}
                self.completion_sweep = 0
                break

    def draw(self):
        self.screen.fill(BG_DARK)
        self._draw_bg_orbs()

        # Header panel
        header_rect = (30, 15, WIDTH - 60, 95)
        draw_rounded_rect(self.screen, BG_PANEL, header_rect, radius=18,
                          border=1, border_color=GLASS_BORDER)

        # Algorithm name
        draw_text(self.screen, self.algo_name, (55, 28),
                  self.fonts['heading'], TEXT_PRIMARY)

        # Stats
        stats_y = 68
        stats = [
            ("Comparisons", f"{self.comparisons:,}", ACCENT_BLUE),
            ("Swaps", f"{self.swaps:,}", ACCENT_ORANGE),
            ("Time", f"{self.elapsed:.2f}s", ACCENT_TEAL),
            ("Items", str(self.size), TEXT_SECONDARY),
        ]
        sx = 55
        for stat_label, stat_val, color in stats:
            draw_text(self.screen, stat_label, (sx, stats_y),
                      self.fonts['small'], TEXT_TERTIARY)
            val_rect = draw_text(self.screen, stat_val, (sx, stats_y + 16),
                                 self.fonts['stat'], color)
            sx += val_rect.width + 50

        # Status label (right side of header)
        if self.done:
            status_text = "✓ Complete"
            status_color = ACCENT_GREEN
        elif self.paused:
            status_text = "❚❚ Paused"
            status_color = ACCENT_YELLOW
        else:
            status_text = "▶ Sorting..."
            status_color = ACCENT_BLUE
        draw_text(self.screen, status_text, (WIDTH - 200, 35),
                  self.fonts['button'], status_color)

        # Current operation label
        if self.label:
            draw_text(self.screen, self.label, (WIDTH - 200, 68),
                      self.fonts['small'], TEXT_TERTIARY)

        # ── Bar chart ──
        self._draw_bars()

        # ── Speed indicator ──
        self._draw_speed_bar()

        # ── Control buttons ──
        for btn_name, rect, label, color in [
            ('pause', self.btn_pause, "❚❚ Pause" if not self.paused else "▶ Resume", ACCENT_BLUE),
            ('reset', self.btn_reset, "↻ Reset", ACCENT_ORANGE),
            ('back',  self.btn_back,  "← Menu", TEXT_SECONDARY),
        ]:
            hovered = (self.hovered == btn_name)
            if btn_name == 'pause' or btn_name == 'reset':
                bg = (*color, 40 if not hovered else 70)
                border = (*color, 100)
            else:
                bg = BG_PANEL if not hovered else BG_PANEL_HOVER
                border = GLASS_BORDER
            draw_rounded_rect(self.screen, bg, rect, radius=12,
                              border=1, border_color=border)
            draw_text(self.screen, label, rect.center,
                      self.fonts['button'], color if btn_name != 'back' else TEXT_PRIMARY,
                      center=True)

        # Keyboard hints
        draw_text(self.screen, "Space: Pause  •  R: Reset  •  ←→: Speed  •  Backspace: Menu",
                  (WIDTH // 2, HEIGHT - 30), self.fonts['small'], TEXT_TERTIARY, center=True)

    def _draw_bars(self):
        """Draw the bar chart visualization."""
        n = len(self.current_array)
        if n == 0:
            return

        area = self.bar_area
        max_val = max(self.current_array) if self.current_array else 1

        # Bar dimensions
        total_width = area.width
        bar_width = max(2, (total_width - n) / n)
        gap = min(2, max(0, (total_width - bar_width * n) / max(n - 1, 1)))

        for i, val in enumerate(self.current_array):
            bar_h = max(2, int((val / max_val) * (area.height - 20)))
            x = area.x + i * (bar_width + gap)
            y = area.y + area.height - bar_h

            # Determine color
            if i in self.highlighted:
                color = COLOR_MAP.get(self.highlighted[i], COLOR_MAP['default'])
            elif self.done and self.completion_sweep >= 0:
                if i <= self.completion_sweep:
                    color = ACCENT_GREEN
                else:
                    color = COLOR_MAP['default']
            elif i in self.sorted_indices:
                color = COLOR_MAP['sorted']
            else:
                # Gradient from cool to warm based on value
                t = val / max_val
                color = lerp_color((80, 100, 180), (140, 160, 220), t)

            # Draw bar
            bar_rect = pygame.Rect(int(x), int(y), max(2, int(bar_width)), bar_h)
            pygame.draw.rect(self.screen, color, bar_rect, border_radius=min(3, int(bar_width // 2)))

            # Subtle top highlight for glass effect
            if bar_width > 4:
                hl_rect = pygame.Rect(int(x), int(y), max(1, int(bar_width // 2)), min(6, bar_h))
                hl_surf = pygame.Surface((hl_rect.w, hl_rect.h), pygame.SRCALPHA)
                hl_surf.fill((255, 255, 255, 18))
                self.screen.blit(hl_surf, hl_rect.topleft)

    def _draw_speed_bar(self):
        """Draw speed control bar."""
        rect = self.speed_bar_rect
        draw_rounded_rect(self.screen, BG_PANEL, rect, radius=10,
                          border=1, border_color=GLASS_BORDER)

        # Minus button
        minus_hovered = (self.hovered == 'speed-')
        draw_rounded_rect(self.screen, BG_PANEL_HOVER if minus_hovered else BG_PANEL,
                          self.speed_minus, radius=10, border=1, border_color=GLASS_BORDER)
        draw_text(self.screen, "−", self.speed_minus.center,
                  self.fonts['button'], TEXT_PRIMARY, center=True)

        # Plus button
        plus_hovered = (self.hovered == 'speed+')
        draw_rounded_rect(self.screen, BG_PANEL_HOVER if plus_hovered else BG_PANEL,
                          self.speed_plus, radius=10, border=1, border_color=GLASS_BORDER)
        draw_text(self.screen, "+", self.speed_plus.center,
                  self.fonts['button'], TEXT_PRIMARY, center=True)

        # Speed label and dots
        draw_text(self.screen, f"Speed: {SPEED_LABELS[self.speed_idx]}",
                  (rect.centerx, rect.centery),
                  self.fonts['button'], ACCENT_TEAL, center=True)

    def _draw_bg_orbs(self):
        """Ambient background orbs."""
        t = pygame.time.get_ticks() / 4000.0
        orbs = [
            (int(200 + 100 * math.sin(t * 0.6)), int(400 + 80 * math.cos(t)),
             200, (*ACCENT_BLUE[:3], 8)),
            (int(900 + 80 * math.cos(t * 1.2)), int(350 + 60 * math.sin(t * 0.8)),
             160, (*ACCENT_PURPLE[:3], 6)),
        ]
        for ox, oy, radius, color in orbs:
            orb_surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            for r in range(radius, 0, -3):
                alpha = int(color[3] * (r / radius))
                pygame.draw.circle(orb_surf, (*color[:3], alpha), (radius, radius), r)
            self.screen.blit(orb_surf, (ox - radius, oy - radius))


# ═══════════════════════════════════════════════
#  MAIN APPLICATION
# ═══════════════════════════════════════════════
def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Sorting Algorithm Visualizer")
    clock = pygame.time.Clock()

    # Fonts
    try:
        # Try system fonts that look Apple-ish
        font_name = "segoeui"
        fonts = {
            'title':     pygame.font.SysFont(font_name, 42, bold=True),
            'heading':   pygame.font.SysFont(font_name, 30, bold=True),
            'subtitle':  pygame.font.SysFont(font_name, 18),
            'label':     pygame.font.SysFont(font_name, 13, bold=True),
            'button':    pygame.font.SysFont(font_name, 16),
            'button_lg': pygame.font.SysFont(font_name, 20, bold=True),
            'stat':      pygame.font.SysFont(font_name, 16, bold=True),
            'small':     pygame.font.SysFont(font_name, 13),
        }
    except Exception:
        fonts = {k: pygame.font.Font(None, s) for k, s in
                 [('title', 46), ('heading', 34), ('subtitle', 22),
                  ('label', 16), ('button', 20), ('button_lg', 24),
                  ('stat', 20), ('small', 16)]}

    # Screens
    menu = MenuScreen(screen, fonts)
    visualizer = None
    current_screen = 'menu'

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                if current_screen == 'visualizer':
                    current_screen = 'menu'
                    visualizer = None
                else:
                    running = False
            else:
                if current_screen == 'menu':
                    menu.handle_event(event)
                elif current_screen == 'visualizer' and visualizer:
                    visualizer.handle_event(event)

        # Update
        if current_screen == 'menu':
            selection = menu.get_selection()
            if selection:
                algo_name, size = selection
                visualizer = VisualizerScreen(screen, fonts, algo_name, size)
                current_screen = 'visualizer'

        elif current_screen == 'visualizer' and visualizer:
            if visualizer.back_to_menu:
                current_screen = 'menu'
                visualizer = None
            else:
                visualizer.update()

        # Draw
        if current_screen == 'menu':
            menu.draw()
        elif current_screen == 'visualizer' and visualizer:
            visualizer.draw()

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
