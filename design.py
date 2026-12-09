BG, PANEL, BORDER_SILVER, GRID = "#0B0B0E", "#14151A", "#8D99AE", "#3A3D47"
WHITE, CHROME = "#F8F9FA", "#D8DEE9"
LABEL_SILVER, SILVER, SILVER_DARK = "#ADB5BD", "#6C757D", "#2B2D35"
BOARD_WHITE, BOARD_BLACK = "#F2F4F8", "#121216"
CRIMSON, CONFLICT, GLOW = "#D90429", "#EF233C", "#5A0012"
BUTTON_CHROME, BUTTON_WHITE = "#E5E9F0", "#FFFFFF"
BUTTON_SLATE, BUTTON_GUNMETAL = "#495057", "#212529"
TEXT_DARK = "#0B0B0E"
SAFE_RING = "#2EC4B6"
PEACH_CORAL, PEACH_APRICOT, PEACH_OUTLINE = "#FF758F", "#FF9E6D", "#1A1A1D"
STEM_BROWN, LEAF_GREEN, SHINE_WHITE = "#5C3A21", "#2EC4B6", "#FFFFFF"
CANVAS_SIZE, BOARD_MAX = 620, 520


class Art:
    def __init__(self, canvas):
        self.canvas = canvas

    def circle(self, cx, cy, r):
        for inset, colour, width in ((0, SILVER_DARK, 3), (4, SILVER, 1)):
            self.canvas.create_oval(cx - r + inset, cy - r + inset, cx + r - inset, cy + r - inset,
                                    outline=colour, width=width, tags="chrome")
        if r >= 13:
            self.canvas.create_arc(cx - r + 7, cy - r + 7, cx + r - 7, cy + r - 7, start=35, extent=125,
                                   style="arc", outline=CHROME, width=2, tags="chrome")

    def peach(self, cx, cy, s, conflict=False):
        w = max(1, int(s * 0.14))

        def oval(box, fill, outline="", width=1):
            x0, y0, x1, y1 = box
            self.canvas.create_oval(cx + x0 * s, cy + y0 * s, cx + x1 * s, cy + y1 * s,
                                    fill=fill, outline=outline, width=width, tags="peach")

        def line(points, fill, width, **extra):
            coords = []
            for px, py in points:
                coords += [cx + px * s, cy + py * s]
            self.canvas.create_line(*coords, fill=fill, width=width, tags="peach", **extra)

        if conflict:
            oval((-1.35, -1.15, 1.35, 1.25), CONFLICT)
        oval((-0.30, -0.78, 1.08, 0.95), PEACH_APRICOT, PEACH_OUTLINE, w)
        oval((-1.08, -0.78, 0.30, 0.95), PEACH_CORAL, PEACH_OUTLINE, w)
        line(((0.02, -0.62), (0.16, -0.16), (-0.04, 0.30), (0.02, 0.66)),
             PEACH_OUTLINE, max(1, w - 1), smooth=1, capstyle="round")
        oval((-0.78, -0.48, -0.44, 0.02), SHINE_WHITE)
        oval((-0.70, -0.36, -0.58, -0.20), CHROME)
        line(((0, -0.72), (0.08, -1.22)), STEM_BROWN, max(2, w + 1), capstyle="round")
        self.canvas.create_polygon(cx + 0.06 * s, cy - 1.05 * s, cx + 0.82 * s, cy - 1.42 * s,
                                   cx + 0.58 * s, cy - 0.76 * s, fill=LEAF_GREEN,
                                   outline=PEACH_OUTLINE, width=max(1, w - 1), smooth=1, tags="peach")
        line(((0.12, -1.06), (0.66, -1.12)), PEACH_OUTLINE, 1)

    def threat(self, a, b, center):
        x1, y1 = center(*a)
        x2, y2 = center(*b)
        for style in ({"fill": GLOW, "width": 10}, {"fill": CONFLICT, "width": 3, "dash": (7, 5)}):
            self.canvas.create_line(x1, y1, x2, y2, capstyle="round", tags="threat", **style)
