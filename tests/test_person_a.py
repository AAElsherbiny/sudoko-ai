import json
import tempfile
import unittest
from pathlib import Path

from sudoku.board import Board, CELLS, DIGITS
from sudoku.algorithms.csp import peers, build_arcs, init_domains
from sudoku.algorithms.ac3 import revise, ac3, solve_with_ac3
from sudoku.algorithms.trace import export_trace, export_tree

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class BoardTests(unittest.TestCase):
    def test_empty_valid_not_solved(self):
        board = Board()
        self.assertTrue(board.is_valid())
        self.assertFalse(board.is_solved())

    def test_shape_and_values(self):
        for grid in ([[0] * 9] * 8, [[10] * 9] * 9, [[True] * 9] * 9):
            with self.assertRaises(ValueError):
                Board(grid)
        with self.assertRaises(ValueError):
            Board()[0, 0] = -1

    def test_row_col_box_conflicts(self):
        for other in ((0, 7), (8, 0), (1, 1)):
            board = Board()
            board[0, 0] = board[other] = 4
            self.assertEqual(board.conflicts(), {(0, 0), other})
            self.assertFalse(board.is_valid())

    def test_copy_and_file_roundtrip(self):
        board = Board.from_file(EXAMPLES / "easy.txt")
        duplicate = board.copy()
        duplicate[0, 0] = (board[0, 0] + 1) % 10
        self.assertNotEqual(board[0, 0], duplicate[0, 0])
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "board.txt"
            path.write_text(str(board))
            self.assertEqual(Board.from_file(path).grid, board.grid)
            path.write_text("123\n")
            with self.assertRaises(ValueError):
                Board.from_file(path)


class CSPTests(unittest.TestCase):
    def test_unique_symmetric_arcs(self):
        arcs = build_arcs()
        self.assertEqual(len(arcs), 1620)
        self.assertEqual(len(set(arcs)), 1620)
        for cell in CELLS:
            self.assertEqual(len(peers(cell)), 20)
            self.assertNotIn(cell, peers(cell))
            self.assertTrue(all(cell in peers(other) for other in peers(cell)))
        self.assertEqual(set(arcs), {(cell, other) for cell in CELLS for other in peers(cell)})

    def test_initial_domains_independent(self):
        board = Board()
        board[0, 0] = 3
        domains = init_domains(board)
        self.assertEqual(domains[0, 0], {3})
        self.assertEqual(domains[0, 1], DIGITS)
        domains[0, 1].remove(1)
        self.assertEqual(domains[0, 2], DIGITS)

    def test_revise_support(self):
        xi, xj = (0, 0), (0, 1)
        domains = {xi: {1, 2, 3}, xj: {2, 3}}
        self.assertFalse(revise(domains, xi, xj))
        domains[xj] = {2}
        self.assertTrue(revise(domains, xi, xj))
        self.assertEqual(domains[xi], {1, 3})
        self.assertFalse(revise(domains, xi, xj))
        domains[xj] = set()
        self.assertTrue(revise(domains, xi, xj))
        self.assertEqual(domains[xi], set())


class AC3Tests(unittest.TestCase):
    def test_sample_solutions(self):
        for name in ("easy", "intermediate", "hard"):
            with self.subTest(name=name):
                board = Board.from_file(EXAMPLES / f"{name}.txt")
                before = board.copy()
                result = solve_with_ac3(board)
                self.assertTrue(result.solved)
                self.assertTrue(result.board.is_solved())
                self.assertEqual(board.grid, before.grid)
                self.assertTrue(all(not board[cell] or board[cell] == result.board[cell] for cell in CELLS))
                self.assertTrue(all(len(domain) == 1 for domain in result.domains.values()))
                self.assertEqual(len(result.steps), 8 * sum(not board[cell] for cell in CELLS))

    def test_empty_and_hard_stall(self):
        for board in (Board(), Board.from_file(EXAMPLES / "stalled.txt")):
            result = solve_with_ac3(board)
            self.assertEqual(result.status, "stalled")
            self.assertTrue(all(result.domains[cell] for cell in CELLS))
            for xi, xj in build_arcs():
                self.assertTrue(all(any(x != y for y in result.domains[xj]) for x in result.domains[xi]))
            self.assertTrue(ac3(result.domains)[0])

    def test_duplicate_contradiction(self):
        board = Board()
        board[0, 0] = board[0, 1] = 7
        result = solve_with_ac3(board)
        self.assertEqual(result.status, "contradiction")
        self.assertTrue(any(not domain for domain in result.domains.values()))

    def test_locally_valid_but_contradictory(self):
        board = Board()
        for c in range(1, 9):
            board[0, c] = c
        board[1, 0] = 9
        self.assertTrue(board.is_valid())
        self.assertEqual(solve_with_ac3(board).status, "contradiction")

    def test_already_solved(self):
        board = solve_with_ac3(Board.from_file(EXAMPLES / "easy.txt")).board
        result = solve_with_ac3(board)
        self.assertTrue(result.solved)
        self.assertEqual(result.steps, [])

    def test_trace_replay_and_parent_links(self):
        board = Board.from_file(EXAMPLES / "hard.txt")
        result = solve_with_ac3(board)
        domains = init_domains(board)
        history = {}
        for step in result.steps:
            self.assertIn(step.source, peers(step.target))
            self.assertEqual(tuple(sorted(domains[step.target])), step.before)
            self.assertEqual(tuple(sorted(domains[step.source])), step.source_domain)
            self.assertTrue(all(not any(x != y for y in step.source_domain) for x in step.removed))
            if step.parent_id is None:
                self.assertNotEqual(board[step.source], 0)
            else:
                parent = history[step.parent_id]
                self.assertEqual(parent.target, step.source)
                self.assertEqual(parent.after, step.source_domain)
                self.assertEqual(len(parent.after), 1)
            domains[step.target] = set(step.after)
            history[step.id] = step
        self.assertEqual(domains, result.domains)
        self.assertEqual(solve_with_ac3(board).steps, result.steps)

    def test_trace_export(self):
        board = Board.from_file(EXAMPLES / "easy.txt")
        result = solve_with_ac3(board)
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            export_trace(folder / "trace.json", board, result)
            export_tree(folder / "tree.dot", board, result)
            data = json.loads((folder / "trace.json").read_text())
            self.assertEqual(data["status"], "solved")
            self.assertEqual(len(data["steps"]), len(result.steps))
            self.assertIn("digraph AC3", (folder / "tree.dot").read_text())


if __name__ == "__main__":
    unittest.main()
