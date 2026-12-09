"""Tkinter front end for the N-Queens visualiser.

_build_interface() draws the window once, _draw_board() repaints the canvas
from self.board, and _handle_event() shows one event from solver.solve_steps().
"""

import time
from tkinter import *

import solver
from design import *

FONT = "Consolas"


def _font(size, bold=False):
    return (FONT, size, "bold") if bold else (FONT, size)


def _label(parent, text, fg, size=10, bold=False, bg=PANEL, **options):
    return Label(parent, text=text, bg=bg, fg=fg, font=_font(size, bold), **options)


def _button(parent, text, command, bg, fg, border, thickness, size=11, **options):
    """Flat dark button; `border` is the silver highlight around it."""
    return Button(parent, text=text, command=command, bg=bg, fg=fg,
                  activebackground=CHROME, activeforeground=TEXT_DARK,
                  highlightbackground=border, highlightthickness=thickness,
                  relief="flat", bd=0, font=_font(size, True), **options)


class PeachVisualizer:
    def __init__(self, root):
        self.root = root
        root.title("Intelligent N-Queens // Peach Edition")
        root.configure(bg=BG)
        root.resizable(False, False)

        self.n = 8
        self.board = solver.make_empty_board(self.n)
        self.generator = None
        self.auto_running = False
        self.hint = None
        self.start_time = 0.0
        self.found_solutions = []
        self.stats = {"explored": 0, "backtracks": 0, "solutions": 0}
        self.cell = 60
        self.origin_x = 0
        self.origin_y = 0

        self._build_interface()
        self._draw_board()
        self._refresh_stats()
        self._set_status("Ready. Click a cell or press Start AI Solve.", CHROME)

    # ------------------------------------------------------------- the window

    def _build_interface(self):
        header = Frame(self.root, bg=BG)
        header.pack(fill="x", padx=18, pady=(14, 6))
        decor = Canvas(header, width=86, height=40, bg=BG, highlightthickness=0)
        decor.pack(side="left", padx=(0, 6))
        draw_chrome_circle(decor, 20, 20, 15)
        draw_chrome_circle(decor, 55, 21, 12)
        _label(header, "INTELLIGENT N-QUEENS // PEACH EDITION", WHITE, size=17,
               bold=True, bg=BG).pack(side="left")
        _label(self.root, "DFS + Backtracking  |  chrome, obsidian & crimson",
               LABEL_SILVER, bg=BG).pack(anchor="w", padx=20)

        main = Frame(self.root, bg=BG)
        main.pack(padx=16, pady=12)
        board_frame = Frame(main, bg=PANEL, highlightbackground=CHROME,
                            highlightthickness=2)
        board_frame.grid(row=0, column=0, padx=(0, 16))
        self.canvas = Canvas(board_frame, width=CANVAS_SIZE, height=CANVAS_SIZE,
                             bg=BG, highlightthickness=0)
        self.canvas.pack(padx=6, pady=6)
        self.canvas.bind("<Button-1>", self.on_cell_click)

        panel = Frame(main, bg=PANEL, highlightbackground=BORDER_SILVER,
                      highlightthickness=1, width=330)
        panel.grid(row=0, column=1, sticky="n")
        for section in (self._build_size_section, self._build_button_section,
                        self._build_speed_section, self._build_stats_section,
                        self._build_status_section, self._build_legend_section):
            section(panel)

    def _section_title(self, parent, text):
        _label(parent, text, WHITE, bold=True).pack(anchor="w", pady=(12, 4))

    def _build_size_section(self, panel):
        self._section_title(panel, "BOARD SIZE (N = 4 ... 12)")
        row = Frame(panel, bg=PANEL)
        row.pack(anchor="w")
        self.size_var = IntVar(value=8)
        self.size_box = Spinbox(row, from_=4, to=12, width=5,
                                textvariable=self.size_var, bg=BUTTON_GUNMETAL,
                                fg=WHITE, buttonbackground=BUTTON_CHROME,
                                highlightbackground=BORDER_SILVER,
                                highlightthickness=1, font=_font(11),
                                justify="center")
        self.size_box.pack(side="left")
        _button(row, "Apply Size", self.change_size, BUTTON_GUNMETAL, WHITE,
                BORDER_SILVER, 1, size=10, padx=10).pack(side="left", padx=(8, 0))
        self.size_box.bind("<Return>", lambda _event: self.change_size())

    def _build_button_section(self, panel):
        self._section_title(panel, "CONTROLS")
        specs = (
            ("Start AI Solve", self.start_solve, BUTTON_CHROME, TEXT_DARK, SILVER_DARK, 1),
            ("Step Forward", self.step_forward, BUTTON_WHITE, TEXT_DARK, PEACH_OUTLINE, 2),
            ("Next Valid Solution", self.next_solution, BUTTON_SLATE, WHITE, SILVER_DARK, 1),
            ("Check Validity", self.check_validity, BUTTON_GUNMETAL, WHITE, BORDER_SILVER, 2),
            ("Reset Board", self.reset_board, CRIMSON, WHITE, GLOW, 1),
        )
        for spec in specs:
            _button(panel, *spec).pack(fill="x", pady=3, ipady=5)

    def _build_speed_section(self, panel):
        self._section_title(panel, "ANIMATION SPEED  (slow -> instant)")
        self.speed_var = IntVar(value=70)
        self.speed_scale = Scale(panel, from_=1, to=100, orient="horizontal",
                                 variable=self.speed_var, length=300, bg=PANEL,
                                 fg=WHITE, troughcolor=SILVER_DARK,
                                 highlightthickness=0, activebackground=CHROME,
                                 showvalue=True, font=_font(9))
        self.speed_scale.pack()
        _label(panel, "Tip: ~70 is easy to follow; 100 skips the animation.",
               LABEL_SILVER, size=9).pack(anchor="w")

    def _build_stats_section(self, panel):
        self._section_title(panel, "LIVE STATISTICS")
        self.stat_vars = {}
        for key, caption in (("explored", "Explored States"),
                             ("backtracks", "Backtracking Steps"),
                             ("time", "Execution Time"),
                             ("solutions", "Solutions Found")):
            line = Frame(panel, bg=PANEL)
            line.pack(fill="x", pady=1)
            _label(line, caption + ":", LABEL_SILVER, width=20,
                   anchor="w").pack(side="left")
            self.stat_vars[key] = value = StringVar(value="0")
            Label(line, textvariable=value, bg=PANEL, fg=WHITE, width=12,
                  font=_font(11, True), anchor="w").pack(side="left")
            Canvas(panel, height=1, bg=PANEL, highlightthickness=0).pack(fill="x")

    def _build_status_section(self, panel):
        self._section_title(panel, "STATUS / VALIDITY")
        self.status_var = StringVar(value="")
        self.status_label = Label(panel, textvariable=self.status_var, bg=BG,
                                  fg=CHROME, highlightbackground=BORDER_SILVER,
                                  highlightthickness=1, font=_font(10, True),
                                  wraplength=300, justify="left", anchor="w",
                                  padx=8, pady=8)
        self.status_label.pack(fill="x")

    def _build_legend_section(self, panel):
        self._section_title(panel, "LEGEND")
        legend = Frame(panel, bg=PANEL)
        legend.pack(anchor="w")
        for color, text in ((SAFE_RING, "Valid Peach"),
                            (CONFLICT, "Conflict / Backtrack"),
                            (CHROME, "Chrome hint")):
            item = Frame(legend, bg=PANEL)
            item.pack(anchor="w", pady=1)
            Canvas(item, width=14, height=14, bg=color, highlightthickness=1,
                   highlightbackground=BORDER_SILVER).pack(side="left", padx=(0, 6))
            _label(item, text, LABEL_SILVER, size=9).pack(side="left")

    # ------------------------------------------------------------- the board

    def _center_of(self, row, col):
        x = self.origin_x + col * self.cell + self.cell / 2
        y = self.origin_y + row * self.cell + self.cell / 2
        return x, y

    def _cell_box(self, row, col, inset=0):
        """Canvas corners of one cell, pulled in by `inset` pixels per side."""
        x0 = self.origin_x + col * self.cell + inset
        y0 = self.origin_y + row * self.cell + inset
        return x0, y0, x0 + self.cell - 2 * inset, y0 + self.cell - 2 * inset

    def _ring(self, row, col, inset, outline, width, tag, dash=None):
        """A rectangle hugging one cell: safe rings, conflicts and hints."""
        options = {"dash": dash} if dash else {}
        self.canvas.create_rectangle(*self._cell_box(row, col, inset),
                                     outline=outline, width=width, tags=tag,
                                     **options)

    def _draw_chrome_margin(self):
        spots = ((26, 26, 18), (CANVAS_SIZE - 26, 26, 15),
                 (26, CANVAS_SIZE - 26, 15), (CANVAS_SIZE - 26, CANVAS_SIZE - 26, 18),
                 (CANVAS_SIZE // 2, 22, 13), (CANVAS_SIZE // 2, CANVAS_SIZE - 22, 13))
        for cx, cy, r in spots:
            draw_chrome_circle(self.canvas, cx, cy, r)

    def _draw_board(self):
        canvas = self.canvas
        canvas.delete("all")
        self._draw_chrome_margin()

        n = self.n
        self.cell = min(80, BOARD_MAX // n)
        self.origin_x = (CANVAS_SIZE - self.cell * n) // 2
        self.origin_y = (CANVAS_SIZE - self.cell * n) // 2
        bx0, by0 = self.origin_x, self.origin_y
        bx1, by1 = bx0 + self.cell * n, by0 + self.cell * n

        for row in range(n):
            for col in range(n):
                fill = BOARD_WHITE if (row + col) % 2 == 0 else BOARD_BLACK
                canvas.create_rectangle(*self._cell_box(row, col), fill=fill,
                                        outline="", tags="square")
        for i in range(n + 1):
            canvas.create_line(bx0 + i * self.cell, by0, bx0 + i * self.cell, by1,
                               fill=GRID, width=1, tags="grid")
            canvas.create_line(bx0, by0 + i * self.cell, bx1, by0 + i * self.cell,
                               fill=GRID, width=1, tags="grid")
        canvas.create_rectangle(bx0, by0, bx1, by1, outline=CRIMSON, width=5,
                                tags="border")
        canvas.create_rectangle(bx0 + 6, by0 + 6, bx1 - 6, by1 - 6, outline=CHROME,
                                width=2, tags="border")

        # every square on a threatening line, plus the line itself
        conflict = set()
        for (r1, c1), (r2, c2) in solver.threatening_pairs(self.board):
            conflict.add((r1, c1))
            conflict.add((r2, c2))
            draw_threat_line(canvas, (r1, c1), (r2, c2),
                             lambda p: self._center_of(p[0], p[1]))
        for row, col in conflict:
            self._ring(row, col, 2, CONFLICT, 4, "conflict_cell")

        for row, col in enumerate(self.board):
            if col != solver.EMPTY and (row, col) not in conflict:
                self._ring(row, col, 5, CHROME, 2, "safe_ring")
                self._ring(row, col, 8, SAFE_RING, 1, "safe_ring")
        size = self.cell * 0.17
        for row, col in enumerate(self.board):
            if col != solver.EMPTY:
                draw_peach(canvas, *self._center_of(row, col), size,
                           conflict=(row, col) in conflict)

        if self.hint is not None:
            row, col, safe = self.hint
            color = SAFE_RING if safe else CONFLICT
            self._ring(row, col, 2, CHROME if safe else CONFLICT, 3, "hint",
                       dash=(4, 3))
            self._ring(row, col, 7, color, 2, "hint")
            cx, cy = self._center_of(row, col)
            canvas.create_oval(cx - 4, cy - 4, cx + 4, cy + 4, fill=color,
                               outline="", tags="hint")

    # ------------------------------------------------------------ statistics

    def _set_status(self, text, color=CHROME):
        self.status_var.set(text)
        self.status_label.config(fg=color)

    def _refresh_stats(self):
        for key in ("explored", "backtracks", "solutions"):
            self.stat_vars[key].set(str(self.stats[key]))
        elapsed = 0.0
        if self.start_time > 0:
            elapsed = (time.perf_counter() - self.start_time) * 1000.0
        self.stat_vars["time"].set("{:.1f} ms".format(elapsed))

    def _delay_ms(self):
        """Speed 1 -> 784 ms per step, speed 100 -> no delay at all."""
        speed = self.speed_var.get()
        return int(((100 - speed) / 100.0) ** 2 * 784)

    def _stop_auto(self):
        self.auto_running = False

    # -------------------------------------------------------- search control

    def _new_generator(self, use_current_board=True):
        start = self.board[:] if use_current_board else None
        self.generator = solver.solve_steps(self.n, start_board=start)
        self.found_solutions = []
        self.stats = {"explored": 0, "backtracks": 0, "solutions": 0}
        self.start_time = time.perf_counter()
        self._refresh_stats()

    def start_solve(self):
        self._stop_auto()
        self.board = solver.make_empty_board(self.n)
        self.hint = None
        self._new_generator(use_current_board=False)
        self.auto_running = True
        self._set_status("AI is searching...", CHROME)
        self._draw_board()
        self.root.after(self._delay_ms(), self._auto_step)

    def _auto_step(self):
        if not self.auto_running or self.generator is None:
            return
        try:
            event = next(self.generator)
        except StopIteration:
            self.auto_running = False
            self._set_status("Search finished.", CHROME)
            return
        self._handle_event(event)
        if event["type"] in ("solution", "done", "dead_end"):
            self.auto_running = False
            return
        self.root.after(self._delay_ms(), self._auto_step)

    def step_forward(self):
        self._stop_auto()
        if self.generator is None:
            self._new_generator(use_current_board=True)
        try:
            event = next(self.generator)
        except StopIteration:
            self._set_status("No more steps - search is complete.", CHROME)
            return
        self._handle_event(event)

    def next_solution(self):
        self._stop_auto()
        if self.generator is None:
            self._new_generator(use_current_board=True)

        reached_end = False
        found_new = False
        for _ in range(2_000_000):
            try:
                event = next(self.generator)
            except StopIteration:
                reached_end = True
                break
            if event["type"] == "done":
                self._handle_event(event)
                reached_end = True
                break
            if (event["type"] == "solution"
                    and tuple(event["board"]) not in self.found_solutions):
                self._handle_event(event)
                found_new = True
                break

        if found_new:
            self._set_status("Alternative solution #{} found!".format(
                len(self.found_solutions)), SAFE_RING)
        elif reached_end:
            self._set_status("No further solutions exist from this starting board.",
                             CHROME)
        else:
            self._set_status("Still searching... press again.", CHROME)

    def _handle_event(self, event):
        self.stats = dict(event.get("stats", self.stats))
        kind = event["type"]
        row, col = event.get("row"), event.get("col")

        if kind == "try":
            safe = event["safe"]
            self.hint = (row, col, safe)
            self._set_status("Testing ({}, {}): {}".format(
                row, col, "SAFE" if safe else "CONFLICT"),
                SAFE_RING if safe else CONFLICT)
        elif kind == "place":
            self.board = event["board"][:]
            self.hint = None
            self._set_status("Placed Peach at ({}, {}).".format(row, col), SAFE_RING)
        elif kind == "backtrack":
            self.board = event["board"][:]
            self.hint = None
            self._set_status("Backtracking: removed Peach at ({}, {}).".format(
                row, col), CONFLICT)
        elif kind == "solution":
            self.board = event["board"][:]
            self.hint = None
            self.found_solutions.append(tuple(self.board))
            self._set_status("SOLUTION FOUND - all {} Peaches are safe!".format(
                self.n), SAFE_RING)
        elif kind == "done":
            self.hint = None
            self._set_status("Search complete.", CHROME)
        elif kind == "dead_end":
            self.hint = None
            self._set_status("That starting board cannot be solved.", CONFLICT)
        else:
            self.board = event.get("board", self.board)[:]
            self.hint = None

        self._draw_board()
        self._refresh_stats()

    # ---------------------------------------------------- manual play + buttons

    def on_cell_click(self, event):
        self._stop_auto()
        self.generator = None
        self.hint = None
        col = int((event.x - self.origin_x) // self.cell)
        row = int((event.y - self.origin_y) // self.cell)
        if not (0 <= row < self.n and 0 <= col < self.n):
            return
        self.board[row] = solver.EMPTY if self.board[row] == col else col
        self._draw_board()
        self._manual_feedback()

    def check_validity(self):
        self._manual_feedback()

    def _manual_feedback(self):
        pairs = solver.threatening_pairs(self.board)
        count = solver.count_queens(self.board)
        valid = solver.is_valid_solution(self.board)

        if pairs:
            self._set_status("INVALID - {} threatening pair(s) detected.".format(
                len(pairs)), CONFLICT)
        elif valid:
            self._set_status("VALID SOLUTION - {} Peaches, zero conflicts!".format(
                count), SAFE_RING)
        elif count < self.n:
            self._set_status("No conflicts so far. {} of {} Peaches placed.".format(
                count, self.n), SAFE_RING)
        else:
            self._set_status("Keep editing.", CHROME)

        self.stats = {"explored": 0, "backtracks": 0, "solutions": 1 if valid else 0}
        self.start_time = 0.0
        self._refresh_stats()

    def reset_board(self):
        self._stop_auto()
        self.board = solver.make_empty_board(self.n)
        self.generator = None
        self.hint = None
        self.found_solutions = []
        self.stats = {"explored": 0, "backtracks": 0, "solutions": 0}
        self.start_time = 0.0
        self._draw_board()
        self._refresh_stats()
        self._set_status("Board reset. Click cells or start the AI.", CHROME)

    def change_size(self):
        try:
            value = int(self.size_var.get())
        except (TypeError, ValueError):
            value = 8
        self.n = max(4, min(12, value))
        self.size_var.set(self.n)
        self.reset_board()


def main():
    root = Tk()
    PeachVisualizer(root)
    root.mainloop()


if __name__ == "__main__":
    main()
