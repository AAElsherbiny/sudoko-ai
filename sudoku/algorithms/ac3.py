"""AC-3 constraint propagation with a replayable causal trace (Person A)."""
from collections import deque
from dataclasses import dataclass
from time import perf_counter
from typing import Literal

from sudoku.board import Board, Cell, CELLS
from sudoku.algorithms.csp import Arc, Domains, build_arcs, init_domains, peers


@dataclass(frozen=True)
class ReductionStep:
    id: int
    target: Cell
    source: Cell
    before: tuple[int, ...]
    after: tuple[int, ...]
    removed: tuple[int, ...]
    source_domain: tuple[int, ...]
    parent_id: int | None  # Reduction that made the source a singleton; None = given.


@dataclass
class AC3Result:
    board: Board
    domains: Domains
    steps: list[ReductionStep]
    status: Literal["solved", "stalled", "contradiction"]
    arc_checks: int
    elapsed_seconds: float

    @property
    def solved(self) -> bool:
        return self.status == "solved"


def revise(domains: Domains, xi: Cell, xj: Cell) -> bool:
    """Remove values of Xi having no support in Xj under Xi != Xj.

    A value x has support if at least one y in D(Xj) differs from x.
    For inequality, a nonempty domain with two or more values supports every x.
    Mutates only D(Xi); returns True when a value was removed.
    """
    unsupported = {x for x in domains[xi] if not any(x != y for y in domains[xj])}
    domains[xi].difference_update(unsupported)
    return bool(unsupported)


def ac3(domains: Domains, steps: list[ReductionStep] | None = None) -> tuple[bool, int]:
    """Enforce arc consistency in place; return (consistent, arc checks).

    Every changed Xi may invalidate support for its other neighbors, so enqueue
    (Xk, Xi). No need to re-enqueue (Xj, Xi): the values just removed had no
    support in Xj in the first place. A set avoids duplicate pending arcs.
    """
    if steps is None:
        steps = []
    if any(not domain for domain in domains.values()):
        return False, 0
    arcs = build_arcs()
    queue = deque(arcs)
    pending = set(arcs)
    last_singleton: dict[Cell, int] = {}
    checks = 0
    while queue:
        xi, xj = queue.popleft()
        pending.remove((xi, xj))
        checks += 1
        before = tuple(sorted(domains[xi]))
        source_domain = tuple(sorted(domains[xj]))
        if not revise(domains, xi, xj):
            continue
        after = tuple(sorted(domains[xi]))
        step = ReductionStep(len(steps) + 1, xi, xj, before, after,
                             tuple(sorted(set(before) - set(after))),
                             source_domain, last_singleton.get(xj))
        steps.append(step)
        if not after:
            return False, checks
        if len(after) == 1:
            last_singleton[xi] = step.id
        for xk in sorted(peers(xi) - {xj}):
            arc: Arc = (xk, xi)
            if arc not in pending:
                queue.append(arc)
                pending.add(arc)
    return True, checks


def solve_with_ac3(board: Board) -> AC3Result:
    """Reduce domains to a fixed point, then assign all surviving singletons.

    Assigning a singleton to the display board does not add a new CSP constraint:
    it has already propagated through the AC-3 queue. Thus repeating from the
    SAME reduced domains cannot help after the queue empties. A stalled result
    is not proof of unsolvability; search is deliberately owned by Person B.
    The caller's board is never modified.
    """
    start = perf_counter()
    domains = init_domains(board)
    steps: list[ReductionStep] = []
    consistent, checks = ac3(domains, steps)
    reduced = board.copy()
    for cell in CELLS:
        if not board[cell] and len(domains[cell]) == 1:
            reduced[cell] = next(iter(domains[cell]))
    status = ("contradiction" if not consistent else
              "solved" if reduced.is_solved() else "stalled")
    return AC3Result(reduced, domains, steps, status, checks, perf_counter() - start)
