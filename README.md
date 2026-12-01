# Sudoku CSP — AI Lab Assignment 2B

Alexandria University · Faculty of Engineering · Computer and Systems Engineering

A Python Sudoku application demonstrating constraint satisfaction and AC-3 arc consistency. Both parts (Person A: board, CSP, AC-3, Mode 1; Person B: backtracking, generator, board widget, Mode 2, app) are complete.

## Requirements

- Python 3.10 or newer (3.12 recommended)
- Tkinter for the GUI (part of most Python distributions; on Ubuntu install `python3-tk`)
- No pip dependencies. Graphviz is optional for rendering exported DOT files.

## Run Perso## How to run everything

All commands are run from the repository root.

| What | Command |
|---|---|
| **Full application** (start screen, Mode 1, Mode 2) | `python3 main.py` |
| Mode 1 only (AC-3 visualization) | `python3 -m sudoku.ui.mode1_view` |
| All tests | `python3 -m unittest discover -v` |
| Tests on a headless Linux machine | `xvfb-run -a python3 -m unittest discover -v` |
| Benchmark + trace/tree exports (to `outputs/`) | `python3 -m sudoku.benchmark --runs 20` |
| Render an exported tree | `dot -Tsvg outputs/easy_tree.dot -o outputs/easy_tree.svg` |
| Generate a puzzle from Python | `python3 -c "from sudoku.algorithms.generator import generate; print(generate('hard', require_ac3=True))"` |
| Solve a file with backtracking | `python3 -c "from sudoku.board import Board; from sudoku.algorithms.backtracking import solve; print(solve(Board.from_file('examples/stalled.txt')))"` |

### The GUI

`python3 main.py` opens a **start screen** with two buttons (also available from the **Mode** menu, which has Home / Mode 1 / Mode 2 / Quit).

**Mode 1 — AC-3 visualization.** Choose easy, intermediate or hard, then **Generate puzzle** (random, guaranteed solvable by AC-3) or **Load sample**. **Solve / Play** animates every domain reduction; **Next step** advances one; **Pause**, **Reset replay**, **Show final** and the delay slider control playback. The left grid shows each cell's remaining candidates; the **Sudoku board** tab shows the assigned digits; the right tree shows which earlier reduction caused each new one. **Stall demo** shows a puzzle AC-3 cannot finish. **Open board…** loads a text file and **Export trace…** saves JSON and Graphviz DOT files.

**Mode 2 — Enter and solve.** Click a cell and type digits 1-9 (arrow keys move; any other character is rejected). Cells that repeat a digit in a row, column or box turn red immediately. **Solve** validates the board, runs AC-3, and uses backtracking if AC-3 stalls; unsolvable boards report "No solution exists". **Open file…**, **Example** and **Clear** are also available.

### Puzzle file format

Nine lines of nine characters; digits 1-9 are clues, `0` or `.` is empty, spaces and commas are ignored (see `examples/`).

## Tests and report artifacts

```bash
python3 -m unittest discover -v
python3 -m sudoku.benchmark --runs 20
```

Tests require no external packages. GUI smoke tests skip if no display is available; on Linux they can be run using `xvfb-run -a python3 -m unittest discover -v`. The benchmark writes `outputs/benchmark.csv`, JSON reduction histories and Graphviz DOT trees for all four example puzzles. The elapsed time includes AC-3 and trace collection, not animation or file writes. For example, after installing Graphviz, render a tree with:

```bash
dot -Tsvg outputs/easy_tree.dot -o outputs/easy_tree.svg
```

The full report is a shared deliverable. `Report_Sudoku_CSP.pdf` is the lab report (sample runs, trees, timing comparison). `PROJECT_DOCUMENTATION.md` explains the whole project, `docs/person_a_handoff.md` has Person A's measured results, and `docs/Lab_Discussion_Guide.pdf` is the discussion preparation guide.

## Repository layout

```text
sudoku-csp/
├── main.py                       # B: entry point (python3 main.py)
├── README.md
├── discussions.md                # proposed team decisions and API contracts
├── docs/
│   └── person_a_handoff.md        # explanation and report evidence
├── examples/                     # fixed puzzles for independent testing
│   ├── easy.txt
│   ├── intermediate.txt
│   ├── hard.txt
│   └── stalled.txt
├── sudoku/
│   ├── board.py                  # A: board and validity
│   ├── benchmark.py              # A: benchmark/export utility
│   ├── algorithms/
│   │   ├── csp.py                # A: peers, arcs, domains
│   │   ├── ac3.py                # A: revise, queue, solve, step records
│   │   ├── trace.py              # A: trace/tree exports
│   │   ├── backtracking.py       # B
│   │   └── generator.py          # B
│   └── ui/
│       ├── mode1_view.py         # A: domain grid, animation and tree
│       ├── board_view.py         # B: shared widget
│       ├── mode2_view.py         # B
│       └── app.py                # B
└── tests/
    ├── test_person_a.py
    └── test_mode1.py
```

## Integration checklist

| Task | Owner | Status |
|---|---|---|
| Board representation and conflicts | A | Complete |
| CSP peers, directed arcs, initial domains | A | Complete |
| AC-3 revise, queue, singleton assignment | A | Complete |
| Mode 1 animation and domain/tree display | A | Complete with sample boards |
| Mode 1 call to random generator and shared board | A/B | API wired; B implementation pending |
| Trace exports and benchmark | A | Complete |
| Backtracking, generator, reusable board widget | B | Complete |
| Main app, Mode 2 and live input bonus | B | Complete |
| Full integration, peer review, final report | Both | Pending |

See `PROJECT_DOCUMENTATION.md` for a detailed explanation of the whole project.
