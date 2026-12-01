# Sudoku CSP — AI Lab Assignment 2B

Alexandria University · Faculty of Engineering · Computer and Systems Engineering

A Python Sudoku application demonstrating constraint satisfaction and AC-3 arc consistency. Person A's implementation is complete; Person B's modules are intentionally left as documented interfaces for their own implementation.

## Requirements

- Python 3.10 or newer (3.12 recommended)
- Tkinter for the GUI (part of most Python distributions; on Ubuntu install `python3-tk`)
- No pip dependencies. Graphviz is optional for rendering exported DOT files.

## Run Person A independently

From the repository root:

```bash
python3 -m sudoku.ui.mode1_view
```

Select easy, intermediate or hard, then **Load sample**. Select **Solve / Play** to animate the AC-3 reductions, or **Next step** to inspect each reduction. Pause, reset, adjust the delay or show the final result. The left grid displays candidates, givens and singleton assignments; the right causal tree shows why each candidate was removed. The stall demo illustrates why binary AC-3 is not a complete Sudoku solver. Open board accepts a text file with nine rows, digits 1–9, 0/dot for empty cells and optional spaces or commas.

**Generate puzzle** is connected to Person B's generator interface. It explicitly reports that generation is not implemented until Person B finishes it. The standalone preview deliberately uses the CSP domain visualization only, not Person B's shared BoardView. `main.py` and the application menu are Person B's tasks and do not launch the application yet.

## Tests and report artifacts

```bash
python3 -m unittest discover -v
python3 -m sudoku.benchmark --runs 20
```

Tests require no external packages. GUI smoke tests skip if no display is available; on Linux they can be run using `xvfb-run -a python3 -m unittest discover -v`. The benchmark writes `outputs/benchmark.csv`, JSON reduction histories and Graphviz DOT trees for all four example puzzles. The elapsed time includes AC-3 and trace collection, not animation or file writes. For example, after installing Graphviz, render a tree with:

```bash
dot -Tsvg outputs/easy_tree.dot -o outputs/easy_tree.svg
```

The full report is a shared deliverable and is not written here. `docs/person_a_handoff.md` includes explanation and measured results to help prepare it.

## Repository layout

```text
sudoku-csp/
├── main.py                       # B: final entry point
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
│   │   ├── backtracking.py       # B: TODO
│   │   └── generator.py          # B: TODO
│   └── ui/
│       ├── mode1_view.py         # A: domain grid, animation and tree
│       ├── board_view.py         # B: TODO shared widget
│       ├── mode2_view.py         # B: TODO
│       └── app.py                # B: TODO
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
| Backtracking, generator, reusable board widget | B | TODO |
| Main app, Mode 2 and live input bonus | B | TODO |
| Full integration, peer review, final report | Both | Pending |
