"""Turns the DFS search into a stream of events the interface can animate."""

# count_queens, is_valid_solution and threatening_pairs are re-exported here
# because main.py reads them off this module.
from board import (EMPTY, count_queens, is_valid_solution, make_empty_board,
                   threatening_pairs)
from dfs import dfs


def solve_steps(n, start_board=None):
    """Yield one event per search step: start, try, place, backtrack,
    solution, dead_end, done. Every event carries a board snapshot and the
    running stats."""
    board = make_empty_board(n) if start_board is None else list(start_board)
    stats = {"explored": 0, "backtracks": 0, "solutions": 0}

    yield {"type": "start", "board": board[:], "stats": dict(stats)}

    for move in dfs([c for c in board if c != EMPTY], board, 0):
        kind = move[0]
        event = {"type": kind}

        if kind == "try":
            stats["explored"] += 1
            event.update(row=move[1], col=move[2], safe=move[3])
        elif kind in ("place", "backtrack"):
            if kind == "backtrack":
                stats["backtracks"] += 1
            event.update(row=move[1], col=move[2])
        elif kind == "solution":
            stats["solutions"] += 1

        event["board"] = board[:]
        event["stats"] = dict(stats)
        yield event

    yield {"type": "done", "board": board[:], "stats": dict(stats)}
