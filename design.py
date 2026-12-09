"""Colours, sizes and the drawing routines the visualiser uses.

Every colour name here is the one the UI code refers to, so a re-skin means
editing this file only.
"""

# --- surfaces
BG, PANEL, BORDER_SILVER, GRID = "#0B0B0E", "#14151A", "#8D99AE", "#3A3D47"
WHITE, CHROME = "#F8F9FA", "#D8DEE9"
LABEL_SILVER, SILVER, SILVER_DARK = "#ADB5BD", "#6C757D", "#2B2D35"

# --- board squares
BOARD_WHITE, BOARD_BLACK = "#F2F4F8", "#121216"

# --- crimson accent
CRIMSON, CONFLICT, GLOW = "#D90429", "#EF233C", "#5A0012"

# --- buttons
BUTTON_CHROME, BUTTON_WHITE = "#E5E9F0", "#FFFFFF"
BUTTON_SLATE, BUTTON_GUNMETAL = "#495057", "#212529"
TEXT_DARK = "#0B0B0E"

# --- pieces
SAFE_RING = "#2EC4B6"
PEACH_CORAL, PEACH_APRICOT, PEACH_OUTLINE = "#FF758F", "#FF9E6D", "#1A1A1D"
STEM_BROWN, LEAF_GREEN, SHINE_WHITE = "#5C3A21", "#2EC4B6", "#FFFFFF"

CANVAS_SIZE, BOARD_MAX = 620, 520


def draw_chrome_circle(canvas, cx, cy, r):
    """Two concentric silver rings, plus a chrome glint on the bigger ones."""
    for inset, colour, width in ((0, SILVER_DARK, 3), (4, SILVER, 1)):
        canvas.create_oval(
            cx - r + inset, cy - r + inset, cx + r - inset, cy + r - inset,
            outline=colour, width=width, tags="chrome"
        )
    if r >= 13:
        canvas.create_arc(
            cx - r + 7, cy - r + 7, cx + r - 7, cy + r - 7,
            start=35, extent=125, style="arc",
            outline=CHROME, width=2, tags="chrome"
        )


def draw_peach(canvas, cx, cy, s, conflict=False):
    """One peach centred on (cx, cy); `s` scales every coordinate below.

    All shapes are described as fractions of `s` around the centre, so the
    drawing stays the same at any cell size.
    """
    w = max(1, int(s * 0.14))

    def oval(box, fill, outline="", width=1):
        x0, y0, x1, y1 = box
        canvas.create_oval(
            cx + x0 * s, cy + y0 * s, cx + x1 * s, cy + y1 * s,
            fill=fill, outline=outline, width=width, tags="peach"
        )

    def line(points, fill, width, **extra):
        coords = []
        for px, py in points:
            coords += [cx + px * s, cy + py * s]
        canvas.create_line(*coords, fill=fill, width=width, tags="peach", **extra)

    if conflict:
        oval((-1.35, -1.15, 1.35, 1.25), CONFLICT)                      # red halo
    oval((-0.30, -0.78, 1.08, 0.95), PEACH_APRICOT, PEACH_OUTLINE, w)   # right cheek
    oval((-1.08, -0.78, 0.30, 0.95), PEACH_CORAL, PEACH_OUTLINE, w)     # left cheek
    line(((0.02, -0.62), (0.16, -0.16), (-0.04, 0.30), (0.02, 0.66)),
         PEACH_OUTLINE, max(1, w - 1), smooth=1, capstyle="round")      # centre crease
    oval((-0.78, -0.48, -0.44, 0.02), SHINE_WHITE)                      # shine
    oval((-0.70, -0.36, -0.58, -0.20), CHROME)                          # shine glint
    line(((0, -0.72), (0.08, -1.22)), STEM_BROWN, max(2, w + 1),
         capstyle="round")                                              # stem
    canvas.create_polygon(
        cx + 0.06 * s, cy - 1.05 * s,
        cx + 0.82 * s, cy - 1.42 * s,
        cx + 0.58 * s, cy - 0.76 * s,
        fill=LEAF_GREEN, outline=PEACH_OUTLINE, width=max(1, w - 1),
        smooth=1, tags="peach"
    )                                                                   # leaf
    line(((0.12, -1.06), (0.66, -1.12)), PEACH_OUTLINE, 1)              # leaf vein


def draw_threat_line(canvas, p1, p2, center_of):
    """Glow underneath, dashed crimson on top, between two cell centres."""
    x1, y1 = center_of(p1)
    x2, y2 = center_of(p2)
    for style in ({"fill": GLOW, "width": 10},
                  {"fill": CONFLICT, "width": 3, "dash": (7, 5)}):
        canvas.create_line(x1, y1, x2, y2, capstyle="round", tags="threat", **style)
