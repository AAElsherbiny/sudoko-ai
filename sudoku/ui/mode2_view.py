"""Mode 2: user-entered puzzle, validation and solving (Person B)."""
import tkinter as tk
from pathlib import Path
from tkinter import ttk, filedialog, messagebox

from sudoku.board import Board, CELLS
from sudoku.algorithms.ac3 import solve_with_ac3
from sudoku.algorithms.backtracking import solve
from sudoku.ui.board_view import BoardView

BG, INK = "#f3f5f8", "#172b40"


class Mode2View(tk.Frame):
    """Type or load any puzzle; conflicts are highlighted live (bonus)."""

    def __init__(self, master):
        super().__init__(master, bg=BG, padx=16, pady=12)
        self.status = tk.StringVar(value="Enter a puzzle (digits 1-9) or load one, then press Solve.")
        tk.Label(self, text="Sudoku solver — your own puzzle", font=("TkDefaultFont", 20, "bold"),
                 fg=INK, bg=BG).pack(anchor="w")
        tk.Label(self, text="Conflicting cells turn red as you type. Solve uses AC-3 first, "
                            "then backtracking if AC-3 stalls.", fg=INK, bg=BG).pack(anchor="w", pady=(2, 10))
        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(0, 10))
        for text, command in (("Solve", self.solve), ("Clear", self.clear), ("Open file…", self.open_file),
                              ("Example", self.example)):
            ttk.Button(bar, text=text, command=command).pack(side="left", padx=2)
        self.board_view = BoardView(self, editable=True)
        self.board_view.pack(pady=4)
        self.board_view.on_change = self._live_check
        tk.Label(self, textvariable=self.status, bg=INK, fg="white", padx=10, pady=8, anchor="w",
                 justify="left", wraplength=950).pack(fill="x", side="bottom")

    def _live_check(self):
        try:
            board = self.board_view.get_board()
        except ValueError:
            return
        self.board_view.highlight(conflicts=board.conflicts())

    def clear(self):
        self.board_view.set_board(Board())
        self.status.set("Board cleared.")

    def example(self):
        self.board_view.set_board(Board.from_file(Path(__file__).resolve().parents[2] / "examples" / "stalled.txt"))
        self.status.set("Loaded the stalled example: AC-3 alone cannot finish it, backtracking can.")

    def open_file(self):
        path = filedialog.askopenfilename(parent=self, filetypes=[("Sudoku text", "*.txt"), ("All files", "*")])
        if path:
            try:
                self.board_view.set_board(Board.from_file(path))
                self.status.set(f"Loaded {path}")
            except (ValueError, OSError) as exc:
                messagebox.showerror("Invalid file", str(exc), parent=self)

    def solve(self):
        try:
            board = self.board_view.get_board()
        except ValueError as exc:
            self.status.set(f"Invalid input: {exc}")
            return
        conflicts = board.conflicts()
        if conflicts:
            self.board_view.highlight(conflicts=conflicts)
            self.status.set(f"Invalid puzzle: {len(conflicts)} cells repeat a digit in a row, column or box.")
            return
        givens = {cell for cell in CELLS if board[cell]}
        ac3 = solve_with_ac3(board)
        if ac3.solved:
            solution, how = ac3.board, f"AC-3 alone ({len(ac3.steps)} reductions)"
        elif ac3.status == "contradiction":
            solution, how = None, ""
        else:
            solution, how = solve(board), "AC-3 stalled, so backtracking finished it"
        if solution is None:
            self.board_view.highlight()
            self.status.set("No solution exists for this puzzle.")
            return
        self.board_view.set_board(solution, givens=givens)
        self.status.set(f"Solved with {how}. Your clues are shaded blue.")
