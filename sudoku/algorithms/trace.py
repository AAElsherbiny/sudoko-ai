"""Export real AC-3 reductions for the assignment report (Person A)."""
import json
from dataclasses import asdict
from pathlib import Path

from sudoku.board import Board, Cell, CELLS
from sudoku.algorithms.ac3 import AC3Result


def cell_name(cell: Cell) -> str:
    return f"R{cell[0] + 1}C{cell[1] + 1}"


def domain_text(values) -> str:
    return "{" + ", ".join(map(str, values)) + "}" if values else "∅"


def export_trace(path: str | Path, initial: Board, result: AC3Result) -> None:
    """JSON includes the initial board and exact chronological domain changes."""
    data = {"initial_grid": initial.grid, "final_grid": result.board.grid,
            "status": result.status, "arc_checks": result.arc_checks,
            "elapsed_seconds": result.elapsed_seconds,
            "domains": {cell_name(cell): sorted(values) for cell, values in result.domains.items()},
            "steps": [asdict(step) for step in result.steps]}
    Path(path).write_text(json.dumps(data, indent=2), encoding="utf-8")


def export_tree(path: str | Path, initial: Board, result: AC3Result) -> None:
    """Graphviz DOT causal forest: roots are givens, edges are source dependencies.

    This is a trace tree, not a backtracking search tree or a full proof DAG.
    Chronological JSON retains all the target's earlier domain changes.
    """
    lines = ['digraph AC3 {', '  rankdir=LR;', '  node [shape=box, fontsize=10];']
    for cell in CELLS:
        if initial[cell]:
            name = cell_name(cell)
            lines.append(f'  g{name} [label="{name} = {initial[cell]} (given)", shape=oval];')
    for step in result.steps:
        target = cell_name(step.target)
        label = f"#{step.id} {target}: {domain_text(step.before)} -> {domain_text(step.after)}"
        lines.append(f'  s{step.id} [label="{label}"];')
        parent = f"s{step.parent_id}" if step.parent_id is not None else f"g{cell_name(step.source)}"
        lines.append(f'  {parent} -> s{step.id} [label="remove {domain_text(step.removed)}"];')
    lines.append('}')
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")
