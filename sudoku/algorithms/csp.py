"""Binary CSP formulation of Sudoku (Person A)."""
from sudoku.board import Board, Cell, CELLS, DIGITS, UNITS

Arc = tuple[Cell, Cell]
Domains = dict[Cell, set[int]]

# Build once: overlapping row/box constraints must not create duplicate peers.
PEERS = {cell: frozenset(other for unit in UNITS if cell in unit
                         for other in unit if other != cell) for cell in CELLS}


def peers(cell: Cell) -> frozenset[Cell]:
    """The 20 distinct cells constrained to differ from this cell."""
    return PEERS[cell]


def build_arcs() -> list[Arc]:
    """Return all 1,620 directed inequality arcs in deterministic order."""
    return [(cell, other) for cell in CELLS for other in sorted(peers(cell))]


def init_domains(board: Board) -> Domains:
    """Givens get singleton domains; empty cells start with all nine digits."""
    return {cell: {board[cell]} if board[cell] else set(DIGITS) for cell in CELLS}
