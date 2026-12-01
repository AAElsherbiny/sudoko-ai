"""Random puzzle generator (Person B).

Method: build a random full grid by randomized backtracking, then remove clues in a
random order. A removal is kept only if the puzzle still has exactly one solution
(and, with require_ac3, is still fully solved by pure AC-3).
"""
import random
from sudoku.board import Board, CELLS
from sudoku.algorithms.backtracking import solve, count_solutions
from sudoku.algorithms.ac3 import solve_with_ac3

CLUE_RANGES = {"easy": (38, 45), "intermediate": (32, 37), "hard": (26, 31)}
MAX_ATTEMPTS = 200


def generate_full() -> Board:
    """Return a randomly generated completed valid Sudoku using backtracking."""
    return solve(Board(), random.Random())


def generate(difficulty: str, *, require_ac3: bool = False) -> Board:
    """Return a puzzle (not its solution) whose clue count is in the difficulty range."""
    if difficulty not in CLUE_RANGES:
        raise ValueError(f"Unknown difficulty {difficulty!r}; use easy, intermediate or hard.")
    low, high = CLUE_RANGES[difficulty]
    for _ in range(MAX_ATTEMPTS):
        puzzle = generate_full()
        target = random.randint(low, high)
        clues = 81
        cells = list(CELLS)
        random.shuffle(cells)
        for cell in cells:
            if clues <= target:
                break
            old = puzzle[cell]
            puzzle[cell] = 0
            ok = count_solutions(puzzle) == 1
            if ok and require_ac3:
                ok = solve_with_ac3(puzzle).solved
            if ok:
                clues -= 1
            else:
                puzzle[cell] = old
        if low <= clues <= high:
            return puzzle
    raise RuntimeError(f"Could not generate a {difficulty} puzzle"
                       f"{' solvable by AC-3' if require_ac3 else ''} after {MAX_ATTEMPTS} attempts.")
