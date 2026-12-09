"""N-Queens visualiser: the window, the board view and the animation."""

import time
from tkinter import *

from board import Board
from design import *
from solver import Search

FONT = "Consolas"
NO_STATS = {"explored": 0, "backtracks": 0, "solutions": 0}


def font(size, bold=False):
    return (FONT, size, "bold") if bold else (FONT, size)


class Panel:
    """Every widget of the side panel, built once in build()."""

    def __init__(self, app, parent):
        self.app = app
        self.frame = Frame(parent, bg=PANEL, highlightbackground=BORDER_SILVER,
                           highlightthickness=1, width=330)
        self.frame.grid(row=0, column=1, sticky="n")
        self.build()

    def build(self):
        self.title("BOARD SIZE (N = 4 ... 12)")
        row = Frame(self.frame, bg=PANEL)
        row.pack(anchor="w")
        self.size = IntVar(value=8)
        Spinbox(row, from_=4, to=12, width=5, textvariable=self.size,
                bg=BUTTON_GUNMETAL, fg=WHITE, buttonbackground=BUTTON_CHROME,
                highlightbackground=BORDER_SILVER, highlightthickness=1,
                font=font(11), justify="center").pack(side="left")
        self.button(row, "Apply Size", self.app.change_size, BUTTON_GUNMETAL,
                    WHITE, BORDER_SILVER, 1, size=10, padx=10).pack(side="left", padx=(8, 0))

        self.title("CONTROLS")
        for text, command, bg, fg, border, thickness in (
                ("Start AI Solve", self.app.start_solve, BUTTON_CHROME, TEXT_DARK, SILVER_DARK, 1),
                ("Step Forward", self.app.step_forward, BUTTON_WHITE, TEXT_DARK, PEACH_OUTLINE, 2),
                ("Next Valid Solution", self.app.next_solution, BUTTON_SLATE, WHITE, SILVER_DARK, 1),
                ("Check Validity", self.app.check_validity, BUTTON_GUNMETAL, WHITE, BORDER_SILVER, 2),
                ("Reset Board", self.app.reset_board, CRIMSON, WHITE, GLOW, 1)):
            self.button(self.frame, text, command, bg, fg, border,
                        thickness).pack(fill="x", pady=3, ipady=5)

        self.title("ANIMATION SPEED  (slow -> instant)")
        self.speed = IntVar(value=70)
        Scale(self.frame, from_=1, to=100, orient="horizontal", variable=self.speed,
              length=300, bg=PANEL, fg=WHITE, troughcolor=SILVER_DARK,
              highlightthickness=0, activebackground=CHROME, showvalue=True,
              font=font(9)).pack()
        self.label(self.frame, "Tip: ~70 is easy to follow; 100 skips the animation.",
                   LABEL_SILVER, 9).pack(anchor="w")

        self.title("LIVE STATISTICS")
        self.stats = {key: self.line(caption) for key, caption in (
            ("explored", "Explored States"), ("backtracks", "Backtracking Steps"),
            ("time", "Execution Time"), ("solutions", "Solutions Found"))}

        self.title("STATUS / VALIDITY")
        self.status = StringVar(value="")
        self.status_label = Label(self.frame, textvariable=self.status, bg=BG, fg=CHROME,
                                  highlightbackground=BORDER_SILVER, highlightthickness=1,
                                  font=font(10, True), wraplength=300, justify="left",
                                  anchor="w", padx=8, pady=8)
        self.status_label.pack(fill="x")

        self.title("LEGEND")
        for color, text in ((SAFE_RING, "Valid Peach"),
                            (CONFLICT, "Conflict / Backtrack"),
                            (CHROME, "Chrome hint")):
            item = Frame(self.frame, bg=PANEL)
            item.pack(anchor="w", pady=1)
            Canvas(item, width=14, height=14, bg=color, highlightthickness=1,
                   highlightbackground=BORDER_SILVER).pack(side="left", padx=(0, 6))
            self.label(item, text, LABEL_SILVER, 9).pack(side="left")

    def title(self, text):
        self.label(self.frame, text, WHITE, 10, True).pack(anchor="w", pady=(12, 4))

    def line(self, caption):
        """A caption on the left and a live value on the right."""
        row = Frame(self.frame, bg=PANEL)
        row.pack(fill="x", pady=1)
        self.label(row, caption + ":", LABEL_SILVER, 10, width=20, anchor="w").pack(side="left")
        value = StringVar(value="0")
        Label(row, textvariable=value, bg=PANEL, fg=WHITE, font=font(11, True),
              width=12, anchor="w").pack(side="left")
        Canvas(self.frame, height=1, bg=PANEL, highlightthickness=0).pack(fill="x")
        return value

    def label(self, parent, text, fg, size=10, bold=False, **options):
        return Label(parent, text=text, bg=PANEL, fg=fg, font=font(size, bold), **options)

    def button(self, parent, text, command, bg, fg, border, thickness=1,
               size=11, **options):
        return Button(parent, text=text, command=command, bg=bg, fg=fg,
                      activebackground=CHROME, activeforeground=TEXT_DARK,
                      highlightbackground=border, highlightthickness=thickness,
                      relief="flat", bd=0, font=font(size, True), **options)

    def say(self, text, color=CHROME):
        self.status.set(text)
        self.status_label.config(fg=color)


class BoardView:
    """Draws the squares, the peaches and the hint on one canvas."""

    MARGIN = ((26, 26, 18), (CANVAS_SIZE - 26, 26, 15), (26, CANVAS_SIZE - 26, 15),
              (CANVAS_SIZE - 26, CANVAS_SIZE - 26, 18), (CANVAS_SIZE // 2, 22, 13),
              (CANVAS_SIZE // 2, CANVAS_SIZE - 22, 13))

    def __init__(self, parent):
        self.canvas = Canvas(parent, width=CANVAS_SIZE, height=CANVAS_SIZE,
                             bg=BG, highlightthickness=0)
        self.canvas.pack(padx=6, pady=6)
        self.n = 8
        self.cell = 60
        self.left = self.top = 0

    def center(self, row, col):
        return (self.left + col * self.cell + self.cell / 2,
                self.top + row * self.cell + self.cell / 2)

    def box(self, row, col, inset=0):
        x = self.left + col * self.cell + inset
        y = self.top + row * self.cell + inset
        return x, y, x + self.cell - 2 * inset, y + self.cell - 2 * inset

    def ring(self, row, col, inset, outline, width, tag, dash=None):
        self.canvas.create_rectangle(*self.box(row, col, inset), outline=outline,
                                     width=width, tags=tag,
                                     **({"dash": dash} if dash else {}))

    def cell_at(self, x, y):
        """(row, column) under a click, or None when the click is off the board."""
        col = int((x - self.left) // self.cell)
        row = int((y - self.top) // self.cell)
        return (row, col) if 0 <= row < self.n and 0 <= col < self.n else None

    def draw(self, board, hint=None):
        canvas = self.canvas
        canvas.delete("all")
        for cx, cy, r in self.MARGIN:
            draw_chrome_circle(canvas, cx, cy, r)

        self.n = n = board.n
        self.cell = min(80, BOARD_MAX // n)
        self.left = (CANVAS_SIZE - self.cell * n) // 2
        self.top = (CANVAS_SIZE - self.cell * n) // 2
        right = self.left + self.cell * n
        bottom = self.top + self.cell * n

        for row in range(n):
            for col in range(n):
                fill = BOARD_WHITE if (row + col) % 2 == 0 else BOARD_BLACK
                canvas.create_rectangle(*self.box(row, col), fill=fill,
                                        outline="", tags="square")
        for i in range(n + 1):
            x, y = self.left + i * self.cell, self.top + i * self.cell
            canvas.create_line(x, self.top, x, bottom, fill=GRID, width=1, tags="grid")
            canvas.create_line(self.left, y, right, y, fill=GRID, width=1, tags="grid")
        canvas.create_rectangle(self.left, self.top, right, bottom, outline=CRIMSON,
                                width=5, tags="border")
        canvas.create_rectangle(self.left + 6, self.top + 6, right - 6, bottom - 6,
                                outline=CHROME, width=2, tags="border")

        conflict = set()
        for a, b in board.threats():
            conflict.update((a, b))
            draw_threat_line(canvas, a, b, lambda p: self.center(*p))
        for row, col in conflict:
            self.ring(row, col, 2, CONFLICT, 4, "conflict_cell")

        for row, col in board.placed():
            if (row, col) not in conflict:
                self.ring(row, col, 5, CHROME, 2, "safe_ring")
                self.ring(row, col, 8, SAFE_RING, 1, "safe_ring")
            draw_peach(canvas, *self.center(row, col), self.cell * 0.17,
                       (row, col) in conflict)

        if hint:
            row, col, safe = hint
            color = SAFE_RING if safe else CONFLICT
            self.ring(row, col, 2, CHROME if safe else CONFLICT, 3, "hint", dash=(4, 3))
            self.ring(row, col, 7, color, 2, "hint")
            cx, cy = self.center(row, col)
            canvas.create_oval(cx - 4, cy - 4, cx + 4, cy + 4, fill=color,
                               outline="", tags="hint")


class App:
    """Wires the panel to the board, the search and the animation."""

    MESSAGES = {
        "place": ("Placed Peach at ({row}, {col}).", SAFE_RING),
        "backtrack": ("Backtracking: removed Peach at ({row}, {col}).", CONFLICT),
        "solution": ("SOLUTION FOUND - all {n} Peaches are safe!", SAFE_RING),
        "done": ("Search complete.", CHROME),
        "dead_end": ("That starting board cannot be solved.", CONFLICT),
    }

    def __init__(self, root):
        self.root = root
        root.title("Intelligent N-Queens // Peach Edition")
        root.configure(bg=BG)
        root.resizable(False, False)
        self.board = Board(8)
        self.stats = dict(NO_STATS)
        self.search = None
        self.hint = None
        self.running = False
        self.start_time = 0.0
        self.solutions = []

        header = Frame(root, bg=BG)
        header.pack(fill="x", padx=18, pady=(14, 6))
        decor = Canvas(header, width=86, height=40, bg=BG, highlightthickness=0)
        decor.pack(side="left", padx=(0, 6))
        draw_chrome_circle(decor, 20, 20, 15)
        draw_chrome_circle(decor, 55, 21, 12)
        Label(header, text="INTELLIGENT N-QUEENS // PEACH EDITION", bg=BG, fg=WHITE,
              font=font(17, True)).pack(side="left")
        Label(root, text="DFS + Backtracking  |  chrome, obsidian & crimson", bg=BG,
              fg=LABEL_SILVER, font=font(10)).pack(anchor="w", padx=20)

        main = Frame(root, bg=BG)
        main.pack(padx=16, pady=12)
        board_frame = Frame(main, bg=PANEL, highlightbackground=CHROME,
                            highlightthickness=2)
        board_frame.grid(row=0, column=0, padx=(0, 16))
        self.view = BoardView(board_frame)
        self.view.canvas.bind("<Button-1>", self.on_click)
        self.panel = Panel(self, main)

        self.view.draw(self.board)
        self.refresh_stats()
        self.panel.say("Ready. Click a cell or press Start AI Solve.", CHROME)

    # ------------------------------------------------------------ the search

    def new_search(self, keep_board):
        self.stats = dict(NO_STATS)
        start = list(self.board.cols) if keep_board else None
        self.search = Search(self.board.n, self.stats, start)

    def next_event(self):
        if self.search is None:
            self.new_search(keep_board=True)
        return self.search.next_event()

    def start_solve(self):
        self.running = False
        self.board.clear()
        self.hint = None
        self.new_search(keep_board=False)
        self.running = True
        self.panel.say("AI is searching...", CHROME)
        self.view.draw(self.board)
        self.root.after(self.delay(), self.auto_step)

    def auto_step(self):
        if not self.running:
            return
        event = self.next_event()
        if event is None:
            self.running = False
            self.panel.say("Search finished.", CHROME)
            return
        self.handle(event)
        if event["type"] in ("solution", "done", "dead_end"):
            self.running = False
        else:
            self.root.after(self.delay(), self.auto_step)

    def step_forward(self):
        self.running = False
        event = self.next_event()
        if event is None:
            self.panel.say("No more steps - search is complete.", CHROME)
        else:
            self.handle(event)

    def next_solution(self):
        self.running = False
        while True:
            event = self.next_event()
            if event is None:
                self.panel.say("No further solutions exist from this starting board.", CHROME)
                return
            if event["type"] == "done":
                self.handle(event)
                self.panel.say("No further solutions exist from this starting board.", CHROME)
                return
            if (event["type"] == "solution"
                    and tuple(event["board"]) not in self.solutions):
                self.handle(event)
                self.panel.say("Alternative solution #{} found!".format(
                    len(self.solutions)), SAFE_RING)
                return

    def delay(self):
        """Speed 1 -> 784 ms per step, speed 100 -> no delay at all."""
        return int(((100 - self.panel.speed.get()) / 100.0) ** 2 * 784)

    # ------------------------------------------------------------ the screen

    def handle(self, event):
        kind, row, col = event["type"], event.get("row"), event.get("col")
        self.hint = None
        if kind == "try":
            safe = event["safe"]
            self.hint = (row, col, safe)
            self.panel.say("Testing ({}, {}): {}".format(
                row, col, "SAFE" if safe else "CONFLICT"),
                SAFE_RING if safe else CONFLICT)
        else:
            if kind in ("place", "backtrack", "solution"):
                self.board.cols = list(event["board"])
            if kind == "solution":
                self.solutions.append(tuple(self.board.cols))
            text, color = self.MESSAGES[kind]
            self.panel.say(text.format(row=row, col=col, n=self.board.n), color)
        self.view.draw(self.board, self.hint)
        self.refresh_stats()

    def refresh_stats(self):
        for key in ("explored", "backtracks", "solutions"):
            self.panel.stats[key].set(str(self.stats[key]))
        elapsed = 0.0
        if self.start_time:
            elapsed = (time.perf_counter() - self.start_time) * 1000.0
        self.panel.stats["time"].set("{:.1f} ms".format(elapsed))

    def on_click(self, event):
        self.running = False
        self.search = None
        self.hint = None
        spot = self.view.cell_at(event.x, event.y)
        if spot is None:
            return
        self.board.toggle(*spot)
        self.view.draw(self.board)
        self.check_validity()

    def check_validity(self):
        pairs = self.board.threats()
        count = self.board.count()
        valid = self.board.is_solution()
        if pairs:
            self.panel.say("INVALID - {} threatening pair(s) detected.".format(
                len(pairs)), CONFLICT)
        elif valid:
            self.panel.say("VALID SOLUTION - {} Peaches, zero conflicts!".format(
                count), SAFE_RING)
        elif count < self.board.n:
            self.panel.say("No conflicts so far. {} of {} Peaches placed.".format(
                count, self.board.n), SAFE_RING)
        else:
            self.panel.say("Keep editing.", CHROME)
        self.stats = {"explored": 0, "backtracks": 0, "solutions": 1 if valid else 0}
        self.start_time = 0.0
        self.refresh_stats()

    def reset_board(self):
        self.running = False
        self.board.clear()
        self.search = None
        self.hint = None
        self.solutions = []
        self.stats = dict(NO_STATS)
        self.start_time = 0.0
        self.view.draw(self.board)
        self.refresh_stats()
        self.panel.say("Board reset. Click cells or start the AI.", CHROME)

    def change_size(self):
        try:
            value = int(self.panel.size.get())
        except (TypeError, ValueError, TclError):
            value = 8
        self.board.resize(max(4, min(12, value)))
        self.panel.size.set(self.board.n)
        self.reset_board()


def main():
    root = Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
