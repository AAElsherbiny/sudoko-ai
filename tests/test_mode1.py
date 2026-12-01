"""GUI smoke tests. Skip automatically when Tk has no display."""
import tkinter as tk
import unittest
from unittest.mock import patch

from sudoku.ui.mode1_view import Mode1View


class Mode1Tests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"No graphical display: {exc}")
        self.root.withdraw()
        self.view = Mode1View(self.root, use_shared_board=False)
        self.view.pack()

    def tearDown(self):
        if hasattr(self, "root"):
            self.root.destroy()

    def test_step_reset_and_finish(self):
        self.view.next_step()
        self.assertEqual(self.view.index, 1)
        self.view.finish()
        self.assertEqual(self.view.domains, self.view.result.domains)
        self.assertIn("SOLVED", self.view.status.get())
        self.view.reset()
        self.assertEqual(self.view.index, 0)
        self.view.finish()
        self.assertIn("SOLVED", self.view.status.get())

    def test_play_pause(self):
        self.view.play()
        self.assertIsNotNone(self.view._after_id)
        self.view.pause()
        self.assertIsNone(self.view._after_id)

    def test_stall_and_generation_contract(self):
        self.view.load_sample("stalled")
        self.view.finish()
        self.assertIn("STALLED", self.view.status.get())
        self.view.generate_puzzle()  # real generator (Person B)
        self.view.finish()
        self.assertIn("SOLVED", self.view.status.get())
        self.view.load_sample("hard")
        puzzle = self.view.initial.copy()
        with patch("sudoku.ui.mode1_view.generate", return_value=puzzle) as mocked:
            self.view.difficulty.set("hard")
            self.view.generate_puzzle()
            mocked.assert_called_once_with("hard", require_ac3=True)
        self.view.finish()
        self.assertIn("SOLVED", self.view.status.get())

    def test_shared_widget_contract(self):
        from unittest.mock import MagicMock

        class FakeBoardView(tk.Frame):
            def __init__(self, master, *, editable=False):
                super().__init__(master)
                self.set_board = MagicMock()
                self.highlight = MagicMock()

        with patch("sudoku.ui.board_view.BoardView", FakeBoardView):
            view = Mode1View(self.root)
            view.next_step()
            view.finish()
            board = view.shared_board.set_board.call_args.args[0]
            self.assertTrue(board.is_solved())
            view.destroy()
