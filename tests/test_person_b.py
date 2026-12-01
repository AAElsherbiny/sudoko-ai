"""Tests for Person B: backtracking, generator, BoardView, Mode2View, app."""
import tkinter as tk
import unittest
from pathlib import Path

from sudoku.board import Board, CELLS
from sudoku.algorithms.ac3 import solve_with_ac3
from sudoku.algorithms.backtracking import solve, is_solvable, count_solutions
from sudoku.algorithms.generator import generate, generate_full, CLUE_RANGES

EX = Path(__file__).resolve().parents[1] / "examples"


def clues(board):
    return sum(bool(board[c]) for c in CELLS)


class BacktrackingTests(unittest.TestCase):
    def test_solves_examples_without_mutating(self):
        for name in ("easy", "intermediate", "hard", "stalled"):
            board = Board.from_file(EX / f"{name}.txt")
            before = board.copy().grid
            solution = solve(board)
            self.assertTrue(solution.is_solved())
            self.assertEqual(board.grid, before)
            for c in CELLS:
                if board[c]:
                    self.assertEqual(board[c], solution[c])

    def test_empty_board_solvable(self):
        self.assertTrue(solve(Board()).is_solved())

    def test_duplicate_clues_unsolvable(self):
        board = Board()
        board[0, 0] = board[0, 1] = 5
        self.assertIsNone(solve(board))
        self.assertFalse(is_solvable(board))

    def test_locally_valid_but_unsolvable(self):
        board = Board()
        for col, value in enumerate(range(1, 9)):
            board[0, col] = value      # row 0 needs 9 at column 8 ...
        board[1, 8] = 9                # ... but column 8 already has a 9
        self.assertTrue(board.is_valid())
        self.assertFalse(is_solvable(board))

    def test_count_solutions(self):
        self.assertEqual(count_solutions(Board.from_file(EX / "easy.txt")), 1)
        self.assertEqual(count_solutions(Board(), limit=2), 2)


class GeneratorTests(unittest.TestCase):
    def test_full_grid_valid_and_random(self):
        a, b = generate_full(), generate_full()
        self.assertTrue(a.is_solved())
        self.assertNotEqual(a.grid, b.grid)

    def test_difficulties(self):
        for level, (low, high) in CLUE_RANGES.items():
            puzzle = generate(level)
            self.assertTrue(low <= clues(puzzle) <= high)
            self.assertEqual(count_solutions(puzzle), 1)

    def test_require_ac3(self):
        for level in CLUE_RANGES:
            self.assertTrue(solve_with_ac3(generate(level, require_ac3=True)).solved)

    def test_bad_difficulty(self):
        with self.assertRaises(ValueError):
            generate("impossible")


class GuiTests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"No graphical display: {exc}")
        self.root.withdraw()

    def tearDown(self):
        if hasattr(self, "root"):
            self.root.destroy()

    def test_board_view_roundtrip_and_validation(self):
        from sudoku.ui.board_view import BoardView
        view = BoardView(self.root, editable=True)
        board = Board.from_file(EX / "easy.txt")
        view.set_board(board)
        self.assertEqual(view.get_board().grid, board.grid)
        view.vars[(0, 0)].set("x")           # non-digits are rejected on entry
        self.assertEqual(view.vars[(0, 0)].get(), "")
        view.highlight(target=(0, 0), source=(0, 1), conflicts={(1, 1)})
        view.highlight()                      # clears
        self.assertEqual(view._highlight, {})

    def test_readonly_board_view_marks_givens(self):
        from sudoku.ui.board_view import BoardView
        view = BoardView(self.root)
        view.set_board(Board.from_file(EX / "easy.txt"))
        self.assertEqual(len(view.givens), 42)

    def test_mode2_solves_and_rejects(self):
        from sudoku.ui.mode2_view import Mode2View
        view = Mode2View(self.root)
        view.example()
        view.solve()
        self.assertTrue(view.board_view.get_board().is_solved())
        view.clear()
        view.board_view.vars[(0, 0)].set("5")
        view.board_view.vars[(0, 1)].set("5")
        view.solve()
        self.assertIn("Invalid puzzle", view.status.get())

    def test_app_switches_modes(self):
        from sudoku.ui.app import App
        app = App(self.root)
        self.assertEqual(type(app.frame).__name__, "HomeView")
        app.show_mode2()
        app.show_mode1()
        self.assertIsNotNone(app.frame)


if __name__ == "__main__":
    unittest.main()
