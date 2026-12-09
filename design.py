import os
from tkinter import PhotoImage, TclError

try:
    from PIL import Image, ImageTk
except ImportError:
    Image = None

BG, PANEL, BORDER_SILVER, GRID = "#0B0B0E", "#14151A", "#8D99AE", "#3A3D47"
WHITE, CHROME = "#F8F9FA", "#D8DEE9"
LABEL_SILVER, SILVER, SILVER_DARK = "#ADB5BD", "#6C757D", "#2B2D35"
BOARD_WHITE, BOARD_BLACK = "#F2F4F8", "#121216"
CRIMSON, CONFLICT, GLOW = "#D90429", "#EF233C", "#5A0012"
BUTTON_CHROME, BUTTON_WHITE = "#E5E9F0", "#FFFFFF"
BUTTON_SLATE, BUTTON_GUNMETAL = "#495057", "#212529"
TEXT_DARK = "#0B0B0E"
SAFE_RING = "#2EC4B6"
PEACH_FILL = "#FF9E6D"
CANVAS_SIZE, BOARD_MAX = 620, 520
PEACH_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "peach.png")


class Art:
    def __init__(self, canvas):
        self.canvas = canvas
        self.pieces = {}

    def circle(self, cx, cy, r):
        for inset, colour, width in ((0, SILVER_DARK, 3), (4, SILVER, 1)):
            self.canvas.create_oval(cx - r + inset, cy - r + inset, cx + r - inset, cy + r - inset,
                                    outline=colour, width=width, tags="chrome")
        if r >= 13:
            self.canvas.create_arc(cx - r + 7, cy - r + 7, cx + r - 7, cy + r - 7, start=35, extent=125,
                                   style="arc", outline=CHROME, width=2, tags="chrome")

    def piece(self, size):
        if size not in self.pieces:
            try:
                if Image:
                    self.pieces[size] = ImageTk.PhotoImage(Image.open(PEACH_FILE).resize((size, size), Image.LANCZOS))
                else:
                    raw = PhotoImage(file=PEACH_FILE)
                    self.pieces[size] = raw.subsample(max(1, round(raw.width() / size)))
            except (OSError, TclError):
                self.pieces[size] = None
        return self.pieces[size]

    def peach(self, cx, cy, s, conflict=False):
        if conflict:
            self.canvas.create_oval(cx - 1.35 * s, cy - 1.15 * s, cx + 1.35 * s, cy + 1.25 * s,
                                    fill=CONFLICT, outline="", tags="peach")
        piece = self.piece(int(s * 2.8))
        if piece:
            self.canvas.create_image(cx, cy, image=piece, tags="peach")
        else:
            self.canvas.create_oval(cx - s, cy - s, cx + s, cy + s, fill=PEACH_FILL, outline="", tags="peach")

    def threat(self, a, b, center):
        x1, y1 = center(*a)
        x2, y2 = center(*b)
        for style in ({"fill": GLOW, "width": 10}, {"fill": CONFLICT, "width": 3, "dash": (7, 5)}):
            self.canvas.create_line(x1, y1, x2, y2, capstyle="round", tags="threat", **style)
