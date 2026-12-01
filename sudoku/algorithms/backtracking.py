"""Backtracking solver with the MRV heuristic (Person B)."""
import random
from sudoku.board import Board, CELLS, DIGITS
from sudoku.algorithms.csp import peers


def _candidates(grid: dict, cell) -> set[int]:
    return set(DIGITS) - {grid[p] for p in peers(cell)}


def _search(grid: dict, rng: random.Random | None, limit: int, found: list) -> None:
    """Fill `grid` (dict cell->digit, 0 = empty) recursively, collecting up to `limit` solutions.

    MRV: always branch on the empty cell with the fewest legal digits; a cell with
    zero candidates prunes the branch immediately. If `rng` is given, digit order is
    shuffled (used by the generator); otherwise it is ascending (deterministic).
    """
    best, best_values = None, None
    for cell in CELLS:
        if grid[cell] == 0:
            values = _candidates(grid, cell)
            if best is None or len(values) < len(best_values):
                best, best_values = cell, values
                if len(values) <= 1:
                    break
    if best is None:
        found.append(dict(grid))
        return
    order = sorted(best_values)
    if rng is not None:
        rng.shuffle(order)
    for value in order:
        grid[best] = value
        _search(grid, rng, limit, found)
        grid[best] = 0
        if len(found) >= limit:
            return


def _run(board: Board, limit: int, rng=None) -> list[Board]:
    if not board.is_valid():
        return []
    grid = {cell: board[cell] for cell in CELLS}
    found: list[dict] = []
    _search(grid, rng, limit, found)
    return [Board([[g[(r, c)] for c in range(9)] for r in range(9)]) for g in found]


def solve(board: Board, rng: random.Random | None = None) -> Board | None:
    """Return a solved copy, or None if invalid/unsatisfiable. Does not mutate input."""
    solutions = _run(board, 1, rng)
    return solutions[0] if solutions else None


def count_solutions(board: Board, limit: int = 2) -> int:
    """Number of solutions, stopping once `limit` are found (2 is enough for uniqueness)."""
    return len(_run(board, limit))


def is_solvable(board: Board) -> bool:
    """Return whether a complete valid solution exists."""
    return solve(board) is not None
