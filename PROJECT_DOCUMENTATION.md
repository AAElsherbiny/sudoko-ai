# Sudoku CSP — Full Project Documentation

Alexandria University · Faculty of Engineering · Computer and Systems Engineering · AI Lab 2B

This document explains every part of the project: the idea, the data structures, each algorithm, each module, the GUI, the tests and how to run and extend everything. Person A's and Person B's parts are both covered.

---

## 1. What the project does

Sudoku is modelled as a **Constraint Satisfaction Problem (CSP)**, and two different algorithms work on it:

| Algorithm | Role | Complete? |
|---|---|---|
| **AC-3** (arc consistency) | Prunes candidate digits using constraint propagation. Shows *why* digits are eliminated. | No. It can stall with several candidates left. |
| **Backtracking + MRV** | Depth-first search that always finishes: finds a solution or proves there is none. | Yes. |

The app has two modes:

* **Mode 1 – AC-3 laboratory.** Pick a difficulty, load or generate a puzzle, and watch AC-3 remove candidates step by step. A causal tree shows which earlier reduction caused each new one.
* **Mode 2 – Enter & solve.** Type or load any puzzle. Conflicts turn red live (bonus). Solve runs AC-3 first, and backtracking finishes the job if AC-3 stalls.

Run it: `python3 main.py` (Python 3.10+, Tkinter; no pip packages).

---

## 2. Division of work

| Area | Owner | Files |
|---|---|---|
| Board model, CSP, AC-3, trace exports, benchmark, Mode 1 GUI | **A** | `board.py`, `algorithms/csp.py`, `ac3.py`, `trace.py`, `benchmark.py`, `ui/mode1_view.py` |
| Backtracking, puzzle generator, shared board widget, Mode 2, app shell, entry point | **B** | `algorithms/backtracking.py`, `generator.py`, `ui/board_view.py`, `mode2_view.py`, `app.py`, `main.py` |
| Tests | A: `test_person_a.py`, `test_mode1.py`. B: `test_person_b.py` | `tests/` |

The interfaces were agreed in `discussions.md`. Person B implemented the stubs **without changing any signature**.

---

## 2a. Compliance with the lab requirements (`Lab 2-B.pdf`)

| Requirement in the PDF | Where it is satisfied |
|---|---|
| Mode 1: full game with GUI showing the AI agent solving | `ui/mode1_view.py`: animated AC-3 replay, domain grid and causal tree. Reachable from the app's Mode menu. |
| Mode 2: user inputs a board, agent solves it | `ui/mode2_view.py`: editable grid, validation, AC-3 then backtracking. |
| Backtracking validates that the input is solvable | `backtracking.is_solvable`/`solve`; Mode 2 reports "No solution exists" for unsolvable boards. |
| Backtracking generates a random, solvable puzzle | `generator.generate_full` (randomized backtracking) and `generate` (clue removal checked by backtracking). |
| CSP: cells are variables, domains 1–9, no repeats in row/column/box | `algorithms/csp.py`. |
| Arcs between all pairs in each row, column and box | `build_arcs()`: 1,620 directed arcs. |
| Initial domains: givens reduced to one value, empty cells 1–9 | `init_domains`. |
| Revise and repeat until no change | `revise` and `ac3` (queue until fixed point). |
| Update the grid from singleton domains | `solve_with_ac3` writes singletons to the board. |
| Repeat until nothing changes and the board is full | AC-3 reaches a fixed point; if cells remain open (stalled), Mode 2 continues with backtracking so the board does get filled. |
| Bonus: interactive, flags numbers that violate constraints | Mode 2 highlights conflicting cells in red on every keystroke. |
| Report: sample runs and arc-consistency trees | `python3 -m sudoku.benchmark` exports JSON traces and Graphviz trees; Mode 1 shows the tree live. |
| Report: easy/intermediate/hard comparison with times | Section 10 and the table below. |
| Report: data structures, algorithms, assumptions | Sections 4–9 and 14. |
| Well-commented code; groups of 2; individual discussion | Docstrings throughout; Section 15 has discussion answers. |

Solver time comparison on the example boards (median of 20 runs, this machine, ms; the report should re-measure):

| Board | Clues | AC-3 (A's benchmark) | Backtracking + MRV |
|---|---:|---:|---:|
| Easy | 42 | 5.19 | 0.50 |
| Intermediate | 34 | 6.73 | 0.79 |
| Hard | 27 | 8.48 | 1.34 |
| Stall demo | 23 | 5.70 (does not finish) | 4.56 |

Note that AC-3 here is slower because it also records every reduction for the trace and animation, while backtracking with MRV only searches. Backtracking time grows as clues decrease, and AC-3 time grows with the number of reductions.

---

## 3. Repository layout

```text
sudoko-ai/
├── main.py                    # entry point -> run_app()
├── README.md                  # quick start
├── PROJECT_DOCUMENTATION.md   # this file
├── discussions.md             # team decisions and API contracts
├── docs/person_a_handoff.md   # A's explanation and benchmark evidence
├── examples/                  # easy / intermediate / hard / stalled puzzles (text)
├── sudoku/
│   ├── board.py               # Board class, units, conflicts
│   ├── benchmark.py           # timing + trace export CLI
│   ├── algorithms/
│   │   ├── csp.py             # peers, arcs, initial domains
│   │   ├── ac3.py             # revise, ac3, solve_with_ac3
│   │   ├── trace.py           # JSON / Graphviz exports
│   │   ├── backtracking.py    # solve, is_solvable, count_solutions   (B)
│   │   └── generator.py       # generate_full, generate               (B)
│   └── ui/
│       ├── mode1_view.py      # AC-3 visualization (A)
│       ├── board_view.py      # reusable 9x9 widget (B)
│       ├── mode2_view.py      # user puzzle mode (B)
│       └── app.py             # window, menu, mode switching (B)
└── tests/
```

Layering rule: **algorithms never import the GUI.** The GUI imports algorithms. This keeps the algorithms testable without a display.

---

## 4. Core model — `sudoku/board.py`

* `Cell = (row, col)`, zero-based internally (the UI shows one-based, e.g. `R1C1`).
* `CELLS`: all 81 cells. `ROWS`, `COLS`, `BOXES`: 9 units each. `UNITS = ROWS + COLS + BOXES` (27 units, each containing 9 cells that must hold different digits).
* `Board`: a mutable 9×9 `list[list[int]]`; `0` means empty.
  * Constructor validates shape (9×9) and values (ints 0–9) and raises `ValueError` otherwise.
  * `board[(r, c)]` reads and writes a cell; `copy()` deep-copies.
  * `conflicts()` returns every cell involved in a duplicate in any unit. `is_valid()` is `not conflicts()`.
  * `is_complete()`: no zeros. `is_solved()`: complete and valid.
  * `from_file(path)`: nine non-empty lines of nine characters from `0-9` or `.`, with spaces/commas ignored.

**Important distinction:** `is_valid()` only checks *local* duplicates. A board can be valid yet have no solution (see `test_locally_valid_but_unsolvable`). Only `is_solvable()` (backtracking) answers that.

---

## 5. The CSP formulation — `algorithms/csp.py`

* **Variables:** 81 cells.
* **Domains:** `dict[Cell, set[int]]`. A given has the singleton `{d}`; an empty cell starts with `{1..9}`. Each cell gets its own fresh set.
* **Constraints:** binary `Xi != Xj` for every pair of cells that share a row, column or box.
* **Peers:** each cell has 8 row + 8 column + 8 box cells, but 4 box cells are already in its row/column, so there are **20 distinct peers**.
* **Arcs:** every ordered pair gives a directed arc, so 81 × 20 = **1,620 arcs**. The arcs are directed because AC-3 prunes only the first cell of the pair, even though the constraint itself is symmetric.

Functions: `peers(cell)`, `build_arcs()` (deterministic order), `init_domains(board)`.

---

## 6. AC-3 — `algorithms/ac3.py`

### `revise(domains, xi, xj)`
Removes every `x` from `D(Xi)` that has no *support* in `D(Xj)`, where support means some `y ∈ D(Xj)` with `x != y`. Examples:

* `D(Xi)={1,2,3}`, `D(Xj)={2}` → 2 is removed from Xi.
* `D(Xj)` with two or more values → every x has support, so nothing is removed.

Returns `True` if anything was removed.

### `ac3(domains, steps)`
1. Put all 1,620 arcs into a FIFO `deque`, plus a `pending` set to avoid duplicates.
2. Pop `(Xi, Xj)` and call `revise`.
3. If `D(Xi)` changed, record a `ReductionStep`. If it became empty, return failure. Otherwise re-queue `(Xk, Xi)` for every other peer `Xk` of `Xi`, because Xk may have just lost support.
4. When the queue is empty, every arc is consistent.

It terminates because each successful revise strictly shrinks a finite domain. The domains are mutated in place.

### `ReductionStep`
`id`, `target`, `source`, `before`, `after`, `removed`, `source_domain` and `parent_id`. `parent_id` is the id of the reduction that made the **source** a singleton, or `None` if the source was a given.

### `solve_with_ac3(board)` → `AC3Result`
Runs AC-3 on a copy, then writes every singleton domain into the output board. `status` is one of:

* `solved`: all 81 cells assigned and valid.
* `stalled`: fixed point reached, but some cells still have several candidates. **This does not mean unsolvable.**
* `contradiction`: some domain became empty, so there is no solution.

The result also carries `arc_checks`, `elapsed_seconds` and `steps`. The caller's board is never changed.

**Why AC-3 is incomplete for Sudoku:** with only binary `!=` constraints it can only do "naked single" style elimination. It does not see "this digit fits only one cell in the row" (hidden singles) or any other pattern, and it never guesses.

---

## 7. Backtracking solver — `algorithms/backtracking.py` (Person B)

### Algorithm
Recursive depth-first search over a `dict[Cell, int]` working copy:

1. **MRV (Minimum Remaining Values):** scan the empty cells, compute each one's legal digits (`1..9` minus the digits in its 20 peers), and branch on the cell with the **fewest** options. The scan stops early at a cell with ≤ 1 option.
2. If the chosen cell has **0** options the branch dies at once (dead end).
3. Try each digit: place it, recurse, then undo it.
4. When no empty cell is left, record the solution.

MRV is the "fail-first" heuristic. It sharply cuts the search tree compared with scanning cells in row order.

### API
| Function | Behaviour |
|---|---|
| `solve(board, rng=None)` | Returns a solved **copy**, or `None` if the board has duplicate clues or no solution. Never mutates the input. With an `rng`, digit order is shuffled, which the generator uses to get random grids. |
| `is_solvable(board)` | `solve(board) is not None`. |
| `count_solutions(board, limit=2)` | Counts solutions, stopping at `limit`. A result of 1 means a unique solution. |

An input with local duplicates is rejected immediately (`is_valid()` fails), so duplicate clues return `None`/`False`.

---

## 8. Puzzle generator — `algorithms/generator.py` (Person B)

### `generate_full()`
Calls `solve(Board(), random.Random())`: backtracking on an empty board with shuffled digit order produces a random complete valid grid.

### `generate(difficulty, *, require_ac3=False)`
Difficulty is a **clue-count range** (a heuristic, not a formal human rating):

| Level | Clues |
|---|---|
| easy | 38–45 |
| intermediate | 32–37 |
| hard | 26–31 |

Steps per attempt:

1. Create a full random grid.
2. Pick a random target clue count in the range.
3. Visit the 81 cells in random order. For each, blank it, then keep the removal only if the puzzle still has **exactly one solution** (`count_solutions == 1`) and, with `require_ac3=True`, `solve_with_ac3(...).solved` is still true. Otherwise restore the digit.
4. Stop once the target count is reached. Accept the puzzle if the count falls within the range.

Up to `MAX_ATTEMPTS = 200` attempts are made. After that a descriptive `RuntimeError` is raised, so it never loops forever or silently mislabels a puzzle. An unknown difficulty raises `ValueError`.

`require_ac3=True` is what Mode 1 uses, because Mode 1 is a pure-AC-3 demo: it must never get a puzzle where AC-3 stalls. Typical generation time measured here is under a second (e.g. hard + AC-3 about 0.7 s).

---

## 9. Trace exports — `algorithms/trace.py`

* `export_trace(path, initial, result)` writes the complete chronological history as JSON: initial/final grids, status, arc checks, final domains and every step.
* `export_tree(path, initial, result)` writes a Graphviz DOT **causal forest**. Roots are the givens, and each reduction hangs under the reduction that made its source a singleton.
* It is **not a search tree**, and not a full proof graph. Other earlier reductions of the same target are only in the JSON.
* Render with `dot -Tsvg outputs/easy_tree.dot -o outputs/easy_tree.svg`.

---

## 10. Benchmark — `sudoku/benchmark.py`

`python3 -m sudoku.benchmark --runs 20` runs `solve_with_ac3` repeatedly on the four example puzzles, reports the **median** time (via `perf_counter`) and writes `outputs/benchmark.csv`, JSON traces and DOT trees. Animation and file writing are excluded from the timing. See `docs/person_a_handoff.md` for sample results (easy ≈ 5 ms, intermediate ≈ 7 ms, hard ≈ 8 ms on A's machine).

---

## 11. GUI

All GUI code is Tkinter/ttk (standard library). Animation uses `after()` rather than `sleep()`, so the window stays responsive.

### 11.1 `board_view.py` — `BoardView` (Person B)
A reusable `tk.Frame` holding a 9×9 grid of `Entry` widgets inside 3×3 blocks (the spacing and dark background make the thick box borders).

* `BoardView(master, *, editable=False)`: read-only cells are `disabled`. Editable cells take one digit.
* `set_board(board, *, givens=None)`: repaints values **in place** without rebuilding widgets. Given cells get a blue-grey background. By default, read-only views treat all non-empty cells as givens.
* `get_board()`: parses the grid into a `Board`. Empty, `0` and `.` mean empty. Anything else raises `ValueError` with the row and column.
* `highlight(*, target, source, conflicts)`: replaces all previous highlights. Priority is conflict (red) < source (blue) < target (amber).
* Input filtering: any non-1–9 character is erased as soon as it is typed, and typing over a digit keeps the newest one. Arrow keys move between cells.
* `on_change`: an optional callback fired after each edit, used by Mode 2 for live checking.

### 11.2 `mode1_view.py` — `Mode1View` (Person A)
* Controls: difficulty box, Generate puzzle, Load sample, Stall demo, Open board…, Export trace…, Solve/Play, Pause, Next step, Reset replay, Show final, delay slider.
* **Left:** `DomainGrid` shows each cell's remaining candidates as a 3×3 mini-grid, or the digit if it is a singleton. An optional second tab shows the shared `BoardView`.
* **Right:** a `Treeview` of the causal tree that grows as steps replay.
* AC-3 runs once, up front, as a `solve_with_ac3` call. The GUI **replays** the recorded steps, so the displayed solver time does not depend on the animation delay.
* `generate_puzzle()` calls `generate(difficulty, require_ac3=True)`. Errors are shown in a dialog.
* `destroy()` cancels the pending `after` callback.

### 11.3 `mode2_view.py` — `Mode2View` (Person B)
Layout: a title, buttons (Solve, Clear, Open file…, Example), an editable `BoardView` and a status bar.

* **Live conflict check (bonus):** `board_view.on_change` triggers `_live_check`, which highlights duplicates in red as the user types.
* **Solve flow:**
  1. `get_board()`. If the input is bad, the status bar reports it.
  2. If `board.conflicts()` is non-empty, highlight them and stop: "Invalid puzzle".
  3. Run `solve_with_ac3`:
     * `solved` → use that board ("AC-3 alone").
     * `contradiction` → no solution.
     * `stalled` → `backtracking.solve(board)` finishes it ("AC-3 stalled, so backtracking finished it").
  4. If no solution is found, "No solution exists". Otherwise show the answer, with the user's clues still shaded.
* This makes the difference between the two algorithms visible: AC-3 explains and prunes, and backtracking is the complete fallback.

### 11.4 `app.py` — `App` / `run_app` (Person B)
* A 1120×760 window (minimum 1000×680) with a **Mode** menu (Mode 1, Mode 2, Quit) and **About**.
* `_switch(factory)` destroys the current frame before building the next one, which also cancels a running Mode 1 animation.
* `run_app()` creates the `Tk` root, builds `App` (starts in Mode 1) and enters `mainloop`. `main.py` calls it under a `__main__` guard.

---

## 12. Example puzzles — `examples/`

| File | Clues | Purpose |
|---|---|---|
| `easy.txt` | 42 | solved by AC-3 alone |
| `intermediate.txt` | 34 | solved by AC-3 alone |
| `hard.txt` | 27 | solved by AC-3 alone |
| `stalled.txt` | 23 | AC-3 stalls; shows why backtracking is needed |

---

## 13. Tests

Run: `python3 -m unittest discover -v`. Headless Linux: `xvfb-run -a python3 -m unittest discover -v`. GUI tests skip automatically when there is no display.

Current result: **31 tests, all passing**.

| File | Covers |
|---|---|
| `test_person_a.py` | board validation, parsing, peers/arcs count, revise, AC-3 fixed point, contradictions, trace replay/export |
| `test_mode1.py` | Mode 1 stepping, reset, play/pause, stalled demo, real and mocked generator, mocked BoardView contract |
| `test_person_b.py` | solves all examples without mutating input and keeps the clues; empty board; duplicate clues; locally valid but unsolvable board; solution counting; random full grids differ; clue ranges and unique solutions for each difficulty; `require_ac3`; bad difficulty; BoardView round-trip, input filtering and highlight clearing; Mode 2 solving and invalid input; app mode switching |

One existing Mode 1 test asserted the old "generation not implemented" message. It now asserts that real generation works.

---

## 14. Design decisions

* **Separate layers** (board / algorithms / GUI), with no GUI imports in algorithms.
* **Solvers return copies;** only `ac3(domains)` mutates, and it says so.
* **Local validity ≠ solvability.** `is_valid` and `is_solvable` are separate.
* **Unique-solution puzzles:** the generator keeps a removal only if the solution stays unique, so a puzzle never has an ambiguous answer.
* **Bounded generation:** a fixed attempt count and a clear error, never an infinite loop.
* **Honest labels:** difficulty is by clue count, and the docs say it is not a formal rating.
* **Fair timing:** only solver time is measured, using the median of repeated runs.

---

## 15. Discussion questions with short answers

* **Why are arcs directed?** The revise operation changes only the first cell, so `(X,Y)` and `(Y,X)` are different operations.
* **Why re-queue arcs after a change?** Neighbours of the changed cell may have relied on the removed value for support.
* **AC-3 vs backtracking?** AC-3 prunes using constraints and never guesses, so it can stall. Backtracking guesses and undoes, so it is complete but can be slower.
* **What does MRV do?** It picks the most constrained cell first, so dead ends appear early and the tree stays small.
* **Why check uniqueness in the generator?** A puzzle with several solutions is ambiguous. With `count_solutions(limit=2)`, finding a second solution is enough to reject a removal.
* **Why must Mode 1 use `require_ac3`?** Mode 1 only runs AC-3, so a puzzle that stalls would be a bad demo. Mode 2 handles those cases with backtracking.
* **Is the AC-3 tree a search tree?** No. It is a causal record of which reduction enabled the next one.

---

## 16. How to run everything

```bash
python3 main.py                          # full app (Mode 1 + Mode 2)
python3 -m sudoku.ui.mode1_view          # Mode 1 alone
python3 -m unittest discover -v          # tests
python3 -m sudoku.benchmark --runs 20    # benchmark + exports into outputs/
```

## 17. Possible future work

* Extra propagation (hidden singles, naked pairs) to make propagation stronger than plain AC-3.
* Forward checking or MAC inside backtracking, plus a node counter to compare it with plain backtracking.
* Step-by-step visualization of the backtracking search in Mode 2.
* A formal difficulty rating based on the techniques needed, not the clue count.
