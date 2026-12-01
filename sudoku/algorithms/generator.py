"""Person B — random puzzle generator. Implement these interfaces."""
from sudoku.board import Board


def generate_full() -> Board:
    """Return a randomly generated completed valid Sudoku using backtracking."""
    # TODO(Person B): randomize candidate order in backtracking.
    raise NotImplementedError("Person B: implement generate_full")


def generate(difficulty: str, *, require_ac3: bool = False) -> Board:
    """Return a solvable puzzle; difficulty is easy, intermediate or hard.

    When require_ac3=True, the returned board must be solvable by solve_with_ac3.
    See discussions.md for clue targets and the integration contract.
    """
    # TODO(Person B): remove clues, validate via backtracking, optionally check AC-3.
    raise NotImplementedError("Person B: implement generate")
