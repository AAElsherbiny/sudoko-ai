"""Sudoku board representation and constraint validation (Person A)."""
from pathlib import Path
from typing import Iterable

SIZE = 9
BOX_SIZE = 3
DIGITS = frozenset(range(1, 10))
Cell = tuple[int, int]
CELLS = tuple((row, col) for row in range(SIZE) for col in range(SIZE))
ROWS = tuple(tuple((r, c) for c in range(SIZE)) for r in range(SIZE))
COLS = tuple(tuple((r, c) for r in range(SIZE)) for c in range(SIZE))
BOXES = tuple(tuple((r, c) for r in range(br, br + BOX_SIZE)
                    for c in range(bc, bc + BOX_SIZE))
              for br in range(0, SIZE, BOX_SIZE)
              for bc in range(0, SIZE, BOX_SIZE))
UNITS = ROWS + COLS + BOXES


class Board:
    """Mutable 9x9 board. Zero means empty; duplicate clues are allowed for validation."""

    def __init__(self, grid: Iterable[Iterable[int]] | None = None):
        self.grid = [[0] * SIZE for _ in range(SIZE)] if grid is None else [list(row) for row in grid]
        if len(self.grid) != SIZE or any(len(row) != SIZE for row in self.grid):
            raise ValueError("A Sudoku board must be 9 by 9.")
        if any(type(value) is not int or not 0 <= value <= 9
               for row in self.grid for value in row):
            raise ValueError("Cell values must be integers from 0 to 9.")

    def __getitem__(self, cell: Cell) -> int:
        row, col = cell
        return self.grid[row][col]

    def __setitem__(self, cell: Cell, value: int) -> None:
        if type(value) is not int or not 0 <= value <= 9:
            raise ValueError("Cell values must be integers from 0 to 9.")
        row, col = cell
        self.grid[row][col] = value

    def copy(self) -> "Board":
        return Board(self.grid)

    def conflicts(self) -> set[Cell]:
        """Return every cell involved in a duplicate in any row, column or box."""
        bad = set()
        for unit in UNITS:
            positions: dict[int, list[Cell]] = {}
            for cell in unit:
                value = self[cell]
                if value:
                    positions.setdefault(value, []).append(cell)
            for group in positions.values():
                if len(group) > 1:
                    bad.update(group)
        return bad

    def is_valid(self) -> bool:
        """Local constraint check only, not a proof that a solution exists."""
        return not self.conflicts()

    def is_complete(self) -> bool:
        return all(self[cell] != 0 for cell in CELLS)

    def is_solved(self) -> bool:
        return self.is_complete() and self.is_valid()

    @classmethod
    def from_file(cls, path: str | Path) -> "Board":
        """Read nine rows of digits, optionally separated by spaces/commas; '.' = 0."""
        rows = []
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            compact = "".join(ch for ch in line if not ch.isspace() and ch != ",")
            if not compact:
                continue
            if len(compact) != SIZE or any(ch not in "0123456789." for ch in compact):
                raise ValueError("Each nonempty line must contain exactly nine digits or dots.")
            rows.append([0 if ch == "." else int(ch) for ch in compact])
        return cls(rows)

    def __str__(self) -> str:
        return "\n".join(" ".join(str(value) if value else "." for value in row)
                         for row in self.grid)
