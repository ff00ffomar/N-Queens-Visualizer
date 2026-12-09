"""One search run: its own board copy, the move stream and the counters."""

from board import Board
from dfs import dfs


class Search:
    def __init__(self, n, stats, start=None):
        self.board = Board(n, start)
        self.stats = stats
        self.moves = dfs(self.board, [c for c in self.board.cols
                                      if c != Board.EMPTY], 0)
        self.finished = False

    def next_event(self):
        """Next event dict, or None once the search is over."""
        if self.finished:
            return None
        try:
            move = next(self.moves)
        except StopIteration:
            self.finished = True
            return self.event("done")

        kind = move[0]
        if kind == "try":
            self.stats["explored"] += 1
        elif kind == "backtrack":
            self.stats["backtracks"] += 1
        elif kind == "solution":
            self.stats["solutions"] += 1

        event = self.event(kind)
        if kind in ("try", "place", "backtrack"):
            event["row"], event["col"] = move[1], move[2]
        if kind == "try":
            event["safe"] = move[3]
        return event

    def event(self, kind):
        return {"type": kind, "board": self.board.cols[:], "stats": dict(self.stats)}
