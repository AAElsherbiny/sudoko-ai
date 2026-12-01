"""Person B — backtracking solver. Implement these interfaces."""
from sudoku.board import Board


def solve(board: Board) -> Board | None:
    """Return a solved copy, or None if invalid/unsatisfiable. Do not mutate input."""
    # TODO(Person B): implement recursive backtracking; MRV is recommended.
    raise NotImplementedError("Person B: implement solve")


def is_solvable(board: Board) -> bool:
    """Return whether a complete valid solution exists."""
    # TODO(Person B): use solve and return a boolean.
    raise NotImplementedError("Person B: implement is_solvable")
