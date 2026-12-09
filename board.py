"""Board representation: one list of n columns, indexed by row.

board[row] is the column of the queen in that row, or EMPTY when the row is
still free.
"""

EMPTY = -1


def make_empty_board(n):
    return [EMPTY] * n


def count_queens(board):
    return sum(1 for c in board if c != EMPTY)


def threatens(r1, c1, r2, c2):
    """True when queens on (r1, c1) and (r2, c2) attack each other."""
    return r1 == r2 or c1 == c2 or abs(r1 - r2) == abs(c1 - c2)


def diagonal_clash(board, row, col):
    """True when any queen already on the board attacks (row, col)."""
    return any(c != EMPTY and threatens(r, c, row, col)
               for r, c in enumerate(board))


def threatening_pairs(board):
    """Every pair of placed queens that attack each other."""
    placed = [(r, c) for r, c in enumerate(board) if c != EMPTY]
    return [(placed[i], placed[j])
            for i in range(len(placed))
            for j in range(i + 1, len(placed))
            if threatens(*placed[i], *placed[j])]


def is_valid_solution(board):
    return count_queens(board) == len(board) and not threatening_pairs(board)
