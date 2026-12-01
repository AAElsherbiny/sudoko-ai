# Person A — implementation handoff

## What the solver actually does

The Sudoku board is represented with 81 variables. A cell has eight other cells in its row, eight in its column and eight in its box. Four of the box peers were already counted in row/column, leaving 20 distinct peers. Each cell therefore has 20 outgoing directed arcs; the total is 81 × 20 = 1,620. An arc `(Xi, Xj)` means every possible value in Xi must have some supporting value in Xj under `Xi != Xj`.

Example: Xi has `{1, 2, 3}` and Xj has `{2}`. The value 2 in Xi has no different value in Xj, so revise removes it. Values 1 and 3 still have support. When Xj has two or more different values, every candidate in Xi has support (one of the Xj values is different), so nothing is removed. If the target domain becomes empty, no complete solution can satisfy the current givens.

AC-3 starts with all directed arcs in a deque. It removes one arc at a time and calls revise. When a target loses a candidate, its other incoming arcs are queued again because a neighbor might now have lost support. The pending set prevents duplicate queue entries. Every successful revision strictly shrinks a finite domain, so the algorithm terminates. When the queue becomes empty, all remaining arcs are consistent. All singleton domains are assigned to the output board. Repeating propagation with those same domains would do nothing: singleton constraints already propagated during the queue loop. During GUI replay, singleton values appear immediately as their corresponding reduction happens.

AC-3 is sound, not complete for Sudoku. A nonempty fixed point can still contain several candidate values in one cell; this is reported as `stalled`, not `unsolvable`. A full valid output is `solved`. A wiped-out domain is `contradiction`. Backtracking remains separate and belongs to B. This is why Mode 1 asks B's generator for puzzles that can be solved by pure AC-3, while Mode 2 can handle general puzzles.

## Trace and tree

Every recorded step stores its ID, source and target cells, target before and after, removed values, source domain, and parent step ID. If the source was a given, the node is attached to that given. If the source was assigned through AC-3, the node is attached to the reduction that made that source a singleton. This yields a causal forest showing chains of propagation. Other earlier reductions of a target are in the chronological log; the forest alone is not a complete proof dependency graph. No search branches are invented.

The GUI replays the exact chronological log, updating candidate domains and the tree with each step. It schedules the next event with Tk `after`, not blocking `sleep`, so pause and reset remain responsive. The solver executes before replay; displayed solver time is independent of delay. Export provides all steps as JSON and the causal forest as Graphviz DOT.

## Sample benchmark (development machine)

Measured with 20 runs per static puzzle in the development environment. Times are illustrative and machine-dependent; rerun before writing the final report.

| Board | Givens | Outcome | Assigned | Arc checks | Reductions | Median ms |
|---|---:|---|---:|---:|---:|---:|
| Easy | 42 | Solved | 81 | 2399 | 312 | 5.1921 |
| Intermediate | 34 | Solved | 81 | 3381 | 376 | 6.7250 |
| Hard | 27 | Solved | 81 | 4138 | 432 | 8.4833 |
| Stall demo | 23 | Stalled | 23 | 2215 | 299 | 5.7047 |

The first three are fixed fixtures selected to be solvable by pure AC-3; labels are based on clue count, not formal puzzle difficulty. The stall demo illustrates limits. The counts of reductions on solved fixtures equal eight times the initially empty cells, because each starts with nine candidates and ends with one, and each successful inequality revision removes one candidate. A shorter runtime on a stalled puzzle does not imply it was easier: the solver did less successful propagation.

## Test evidence

18 tests passed, including 4 Tk GUI smoke tests under Xvfb. Tests cover duplicate rows/columns/boxes, invalid input, file parsing, copying, peer and arc counts, independent domains, support checking, complete solutions, fixed-point behavior, contradictions, deterministic trace replay, trace export, play/pause/reset, generator interface and a mocked shared BoardView interface. Real integration with B's backtracking, generator and reusable widget is pending. The GUI was tested on Linux with a virtual display; verify native appearance on the team's machines.

## Discussion questions to practice

- Why are arcs directed even when inequality is symmetric?
- Why do we requeue incoming arcs after a domain changes?
- Why is a singleton assignment not a new constraint after AC-3 already propagated it?
- Why does local validity not imply solvability?
- What is the difference between AC-3 and backtracking?
- What is shown in the causal tree, and why is it not a search tree?
- Why do we exclude animation time from the benchmark?
