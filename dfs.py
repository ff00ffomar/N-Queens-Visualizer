"""Depth-first search with backtracking, written as a generator of moves."""

from board import EMPTY, diagonal_clash, is_valid_solution


def dfs(visited, board, row):
    """Search from `row` down, yielding one move for every step taken.

    Moves: ("try", row, col, safe), ("place", row, col),
    ("backtrack", row, col), ("solution",) or ("dead_end",).
    """
    n = len(board)

    while row < n and board[row] != EMPTY:   # skip rows the user already filled
        row += 1

    if row == n:
        yield ("solution",) if is_valid_solution(board) else ("dead_end",)
        return

    for col in range(n):
        safe = col not in visited and not diagonal_clash(board, row, col)
        yield ("try", row, col, safe)
        if not safe:
            continue

        visited.append(col)
        board[row] = col
        yield ("place", row, col)

        yield from dfs(visited, board, row + 1)

        board[row] = EMPTY
        visited.pop()
        yield ("backtrack", row, col)
