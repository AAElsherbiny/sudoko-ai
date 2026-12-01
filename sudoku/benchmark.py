"""Person A — reproducible solver-only timing and report artifacts."""
import argparse
import csv
from pathlib import Path
from statistics import median

from sudoku.board import Board, CELLS
from sudoku.algorithms.ac3 import solve_with_ac3
from sudoku.algorithms.trace import export_trace, export_tree


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=int, default=20)
    parser.add_argument("--out", type=Path, default=Path("outputs"))
    args = parser.parse_args()
    if args.runs < 1:
        parser.error("--runs must be positive")
    args.out.mkdir(parents=True, exist_ok=True)
    examples = Path(__file__).resolve().parents[1] / "examples"
    rows = []
    for name in ("easy", "intermediate", "hard", "stalled"):
        board = Board.from_file(examples / f"{name}.txt")
        results = [solve_with_ac3(board) for _ in range(args.runs)]
        result = results[-1]
        row = {"board": name, "givens": sum(bool(board[cell]) for cell in CELLS),
               "status": result.status, "assigned": sum(bool(result.board[cell]) for cell in CELLS),
               "arc_checks": result.arc_checks, "reductions": len(result.steps),
               "median_ms": round(median(r.elapsed_seconds for r in results) * 1000, 4),
               "runs": args.runs}
        rows.append(row)
        export_trace(args.out / f"{name}_trace.json", board, result)
        export_tree(args.out / f"{name}_tree.dot", board, result)
        print(" | ".join(f"{key}={value}" for key, value in row.items()))
    with (args.out / "benchmark.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    main()
