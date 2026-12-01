"""Person B — reusable Sudoku board widget. Implement these interfaces."""
import tkinter as tk
from sudoku.board import Board, Cell


class BoardView(tk.Frame):
    def __init__(self, master, *, editable: bool = False):
        super().__init__(master)
        # TODO(Person B): create 9x9 grid, 3x3 borders, colors and editable cells.
        raise NotImplementedError("Person B: implement BoardView")

    def set_board(self, board: Board, *, givens: set[Cell] | None = None) -> None:
        # TODO(Person B): update values and immutable clue styling.
        raise NotImplementedError

    def get_board(self) -> Board:
        # TODO(Person B): read cells; return a Board, raise ValueError for bad input.
        raise NotImplementedError

    def highlight(self, *, target: Cell | None = None, source: Cell | None = None,
                  conflicts: set[Cell] | None = None) -> None:
        # TODO(Person B): clear old highlights then mark target/source/conflicts.
        raise NotImplementedError
