# Decisions and integration agreement

These are proposed defaults selected for the assignment. Both teammates should review and confirm them before changing public interfaces. Keep A and B implementations separate; use a feature branch for B and run the tests before merging.

## Architecture and conventions

| Topic | Decision / reason |
|---|---|
| Language | Python 3.10+; compact code and easy discussion. |
| GUI | Tkinter/ttk; standard library, supports nonblocking scheduled animation. |
| Organization | Separate board model, algorithms, and GUI; no GUI imports in algorithms. |
| Board | `Board` with 9x9 integer grid, zero for empty. Coordinates are `(row, col)`, zero-based internally and one-based in UI. |
| Validation | `Board.is_valid()` checks local duplicates; `is_solvable()` checks existence of a complete solution. These are different. |
| Mutation | `Board` is mutable; solvers return copies and never modify their caller's board. `ac3(domains)` intentionally mutates its domain dictionary. |
| CSP | 81 variables, each with 20 unique peers; 1,620 directed arcs with inequality constraints. |
| Domains | `dict[Cell, set[int]]`, fresh set per cell. Givens singleton; blanks start as 1–9. |
| AC-3 | FIFO deque and pending-arc set; deterministic order; stop at fixed point or first empty domain. No guessing in Person A solver. |
| Difficulty | Clue count heuristic: easy 38–45, intermediate 32–37, hard 26–31. This is not a formal human difficulty rating. |
| Random puzzles | Use randomized backtracking to construct a complete grid, then remove clues. Check solvability with backtracking. Unique solutions recommended (count up to two), not mandatory in the assignment. |
| Mode 1 generation | In addition to backtracking validation, accept only boards pure AC-3 can fully solve (`require_ac3=True`). Try a bounded number of removal orders/attempts; if no puzzle meets the requested range, raise a descriptive RuntimeError rather than loop forever or silently mislabel it. |
| Mode 2 | Accept an arbitrary board, check shape/digits and duplicates, call backtracking to determine solvability; run AC-3 for explanation if desired, use backtracking to finish when it stalls. Clearly distinguish the two algorithms. |
| Report tree | Causal reduction forest rooted at initial givens; every event links to the event that made its source singleton, or to a given. It is not a search tree. JSON retains full chronological history. |
| Timing | Measure solver only with perf_counter; use identical settings, repeated runs and median. Exclude animation, exports and generator time. |

## Public interfaces

Person A (implemented):

```python
Board(grid=None)
board[row, col]               # read / write
board.copy() -> Board
board.is_valid() -> bool
board.conflicts() -> set[Cell]
board.is_complete() -> bool
board.is_solved() -> bool
Board.from_file(path) -> Board
peers(cell) -> frozenset[Cell]
build_arcs() -> list[Arc]
init_domains(board) -> Domains
revise(domains, xi, xj) -> bool
ac3(domains, steps=None) -> tuple[bool, int]
solve_with_ac3(board) -> AC3Result
```

`AC3Result` has `board`, `domains`, `steps`, `status` (`solved`, `stalled`, `contradiction`), `arc_checks`, `elapsed_seconds`, and boolean property `solved`.

Person B (stubs; implement without changing signatures):

```python
solve(board) -> Board | None
is_solvable(board) -> bool
generate_full() -> Board
generate(difficulty, *, require_ac3=False) -> Board
BoardView(master, *, editable=False)
BoardView.set_board(board, *, givens=None) -> None
BoardView.get_board() -> Board
BoardView.highlight(*, target=None, source=None, conflicts=None) -> None
Mode2View(master)
run_app() -> None
```

- `solve` returns a valid completed copy or `None`. `is_solvable` can call it and compare to `None`.
- `generate_full` must randomize legal candidates; `generate` must return the puzzle, not its solution. For `require_ac3=True`, import `solve_with_ac3` and check `.solved` before returning.
- `BoardView` is a Tk frame. `set_board` should repaint values without recreating the widget; given cells get distinct styling. `highlight` replaces previous highlights and can receive `None` for target/source. In editable mode, permit empty inputs and digits 1–9; parse into `Board`.
- Mode 1 is a Tk frame ready for embedding: `Mode1View(parent)` uses the shared BoardView by default; independent preview uses `Mode1View(parent, use_shared_board=False)`. It owns a separate, read-only candidate visualization, not an editable board implementation.
- App should destroy the old mode frame when switching (Mode 1 cancels its scheduled animation in `destroy`). Start with a large window (~1120×760). `main.py` should invoke `run_app` under a `__main__` guard.

## Shared checklist

- [ ] Both teammates confirm these decisions.
- [ ] B implements all TODO(Person B) modules.
- [ ] Add B tests for solvable/unsolvable puzzles, input validation, generator across difficulties and optional uniqueness.
- [ ] Integration: launch main.py, switch modes, generate and solve 3 difficulties, test invalid/unsatisfiable board, and verify live conflicts if bonus implemented.
- [ ] Capture screenshots and solver timings for report; explain data structures and assumptions.
- [ ] Review each other's code and practice individual discussion.
