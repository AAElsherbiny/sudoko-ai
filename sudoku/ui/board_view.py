"""Reusable Sudoku board widget (Person B)."""
import tkinter as tk
from sudoku.board import Board, Cell, CELLS

GIVEN_BG, SINGLE_BG, TARGET_BG, SOURCE_BG, ERROR_BG = "#dce7f3", "white", "#ffe3a1", "#c5ddff", "#f8c7c7"
INK = "#172b40"


class BoardView(tk.Frame):
    """9x9 grid of Entry widgets with thick 3x3 borders.

    Read-only (editable=False) cells are disabled; editable cells accept one digit 1-9
    or stay empty. `on_change` (optional callable) fires after every edit.
    """

    def __init__(self, master, *, editable: bool = False):
        super().__init__(master, bg=INK, padx=2, pady=2)
        self.editable = editable
        self.on_change = None
        self.givens: set[Cell] = set()
        self.vars: dict[Cell, tk.StringVar] = {}
        self.entries: dict[Cell, tk.Entry] = {}
        self._highlight: dict[Cell, str] = {}
        self._guard = False
        for br in range(3):
            for bc in range(3):
                block = tk.Frame(self, bg="#c0cad5")
                block.grid(row=br, column=bc, padx=1, pady=1)
                for r in range(3):
                    for c in range(3):
                        cell = (br * 3 + r, bc * 3 + c)
                        var = tk.StringVar()
                        entry = tk.Entry(block, textvariable=var, width=3, justify="center",
                                         font=("TkDefaultFont", -22, "bold"), relief="flat",
                                         disabledforeground=INK, disabledbackground="white",
                                         fg=INK, bg="white", highlightthickness=0,
                                         state="normal" if editable else "disabled")
                        entry.grid(row=r, column=c, padx=1, pady=1, ipady=4)
                        var.trace_add("write", lambda *_, cell=cell: self._edited(cell))
                        self.vars[cell], self.entries[cell] = var, entry
                        if editable:
                            entry.bind("<Key>", lambda e, cell=cell: self._key(e, cell))

    # -- editing -----------------------------------------------------------
    def _key(self, event, cell):
        """Arrow-key navigation; ignore keys other than digits/editing keys."""
        moves = {"Up": (-1, 0), "Down": (1, 0), "Left": (0, -1), "Right": (0, 1)}
        if event.keysym in moves:
            dr, dc = moves[event.keysym]
            target = ((cell[0] + dr) % 9, (cell[1] + dc) % 9)
            self.entries[target].focus_set()
            return "break"
        return None

    def _edited(self, cell):
        if self._guard:
            return
        text = self.vars[cell].get()
        if len(text) > 1:  # typing over a digit: keep the newest character
            text = text[-1]
        if text and text not in "123456789":
            text = ""
        if text != self.vars[cell].get():
            self._guard = True
            self.vars[cell].set(text)
            self._guard = False
        if self.on_change:
            self.on_change()

    # -- public API --------------------------------------------------------
    def set_board(self, board: Board, *, givens: set[Cell] | None = None) -> None:
        """Repaint values in place; givens (default: all non-empty cells in read-only mode)
        get a distinct background."""
        self.givens = set(givens) if givens is not None else (
            set() if self.editable else {c for c in CELLS if board[c]})
        self._guard = True
        for cell in CELLS:
            entry = self.entries[cell]
            entry.configure(state="normal")
            self.vars[cell].set(str(board[cell]) if board[cell] else "")
            if not self.editable:
                entry.configure(state="disabled")
        self._guard = False
        self._paint()
        if self.on_change:
            self.on_change()

    def get_board(self) -> Board:
        """Parse the grid; raises ValueError on anything that is not empty or 1-9."""
        grid = [[0] * 9 for _ in range(9)]
        for (r, c), var in self.vars.items():
            text = var.get().strip()
            if text in ("", "0", "."):
                continue
            if text not in tuple("123456789"):
                raise ValueError(f"Invalid entry {text!r} at row {r + 1}, column {c + 1}.")
            grid[r][c] = int(text)
        return Board(grid)

    def highlight(self, *, target: Cell | None = None, source: Cell | None = None,
                  conflicts: set[Cell] | None = None) -> None:
        """Replace all previous highlights (conflict < source < target priority)."""
        self._highlight = {c: ERROR_BG for c in (conflicts or ())}
        if source is not None:
            self._highlight[source] = SOURCE_BG
        if target is not None:
            self._highlight[target] = TARGET_BG
        self._paint()

    def _paint(self):
        for cell, entry in self.entries.items():
            color = self._highlight.get(cell, GIVEN_BG if cell in self.givens else SINGLE_BG)
            entry.configure(bg=color, disabledbackground=color)
