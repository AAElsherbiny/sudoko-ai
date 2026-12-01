"""Person A — Mode 1: interactive AC-3 domain visualization and step replay."""
import tkinter as tk
from pathlib import Path
from tkinter import ttk, filedialog, messagebox

from sudoku.board import Board, CELLS
from sudoku.algorithms.ac3 import AC3Result, solve_with_ac3
from sudoku.algorithms.csp import init_domains
from sudoku.algorithms.generator import generate
from sudoku.algorithms.trace import cell_name, domain_text, export_trace, export_tree

EXAMPLES = Path(__file__).resolve().parents[2] / "examples"
BG = "#f3f5f8"
INK = "#172b40"
GIVEN = "#dce7f3"
SINGLETON = "#d9f2e3"
TARGET = "#ffe3a1"
SOURCE = "#c5ddff"
ERROR = "#f8c7c7"


class DomainGrid(tk.Frame):
    """Read-only CSP visualization, not Person B's general editable BoardView."""
    def __init__(self, master):
        super().__init__(master, bg=INK, padx=2, pady=2)
        self.labels = {}
        for br in range(3):
            for bc in range(3):
                block = tk.Frame(self, bg="#c0cad5")
                block.grid(row=br, column=bc, padx=1, pady=1)
                for r in range(3):
                    for c in range(3):
                        cell = (br * 3 + r, bc * 3 + c)
                        label = tk.Label(block, width=7, height=3, pady=0, font=("TkDefaultFont", -12),
                                         bg="white", fg=INK, justify="center")
                        label.grid(row=r, column=c, padx=1, pady=1, sticky="nsew")
                        self.labels[cell] = label

    def show(self, domains, givens, *, target=None, source=None):
        for cell, label in self.labels.items():
            values = domains[cell]
            if len(values) == 1:
                value = str(next(iter(values)))
                font = ("TkDefaultFont", -12, "bold")
                bg = GIVEN if cell in givens else SINGLETON
                # Keep label geometry fixed across singleton / candidate states.
            elif not values:
                value, font, bg = "∅", ("TkDefaultFont", -12, "bold"), ERROR
            else:
                value = "\n".join(" ".join(str(n) if n in values else "·" for n in range(start, start + 3))
                                  for start in (1, 4, 7))
                font, bg = ("TkDefaultFont", -12), "white"
            if cell == source:
                bg = SOURCE
            if cell == target:
                bg = TARGET if values else ERROR
            label.configure(text=value, bg=bg, font=font)


class Mode1View(tk.Frame):
    """Embed in Person B's app; preview can run independently with sample boards."""
    def __init__(self, master, *, use_shared_board: bool = True):
        super().__init__(master, bg=BG, padx=16, pady=12)
        self.initial = Board()
        self.domains = init_domains(self.initial)
        self.givens = set()
        self.result: AC3Result | None = None
        self.index = 0
        self._after_id = None
        self.difficulty = tk.StringVar(value="easy")
        self.speed = tk.IntVar(value=35)
        self.status = tk.StringVar(value="Load a puzzle to begin.")
        self.detail = tk.StringVar(value="Each reduction records the source arc and removed value.")
        self._build(use_shared_board)
        self.load_sample()

    def _build(self, use_shared_board):
        tk.Label(self, text="Sudoku / AC-3 laboratory", font=("TkDefaultFont", 20, "bold"),
                 fg=INK, bg=BG).pack(anchor="w")
        tk.Label(self, text="Inspect the domains, revise arcs, and replay the causal tree.",
                 fg=INK, bg=BG).pack(anchor="w", pady=(0, 4))
        bar = ttk.Frame(self)
        bar.pack(fill="x", pady=(0, 8))
        ttk.Combobox(bar, textvariable=self.difficulty, values=("easy", "intermediate", "hard"),
                     state="readonly", width=13).pack(side="left", padx=(0, 6))
        ttk.Button(bar, text="Generate puzzle", command=self.generate_puzzle).pack(side="left", padx=2)
        ttk.Button(bar, text="Load sample", command=self.load_sample).pack(side="left", padx=2)
        ttk.Button(bar, text="Stall demo", command=lambda: self.load_sample("stalled")).pack(side="left", padx=2)
        ttk.Button(bar, text="Open board…", command=self.open_board).pack(side="left", padx=2)
        ttk.Button(bar, text="Export trace…", command=self.export).pack(side="right", padx=2)
        controls = ttk.Frame(self)
        controls.pack(fill="x", pady=(0, 10))
        ttk.Button(controls, text="Solve / Play", command=self.play).pack(side="left", padx=2)
        ttk.Button(controls, text="Pause", command=self.pause).pack(side="left", padx=2)
        ttk.Button(controls, text="Next step", command=self.next_step).pack(side="left", padx=2)
        ttk.Button(controls, text="Reset replay", command=self.reset).pack(side="left", padx=2)
        ttk.Button(controls, text="Show final", command=self.finish).pack(side="left", padx=2)
        ttk.Label(controls, text="Delay (ms)").pack(side="left", padx=(12, 2))
        tk.Scale(controls, from_=5, to=350, variable=self.speed, orient="horizontal", showvalue=True,
                 length=140, bg=BG, highlightthickness=0).pack(side="left")
        body = ttk.Panedwindow(self, orient="horizontal")
        left = ttk.Frame(body)
        right = ttk.Frame(body)
        body.add(left, weight=0)
        body.add(right, weight=1)
        legend = tk.Frame(left, bg=BG)
        legend.pack(fill="x", side="bottom", pady=4)  # packed first so it is never clipped
        for text, color in [("Given", GIVEN), ("Assigned", SINGLETON), ("Target", TARGET), ("Source", SOURCE), ("Conflict", ERROR)]:
            tk.Label(legend, text=text, bg=color, fg=INK, padx=5, pady=3).pack(side="left", padx=2)
        tabs = ttk.Notebook(left)
        tabs.pack(fill="both", expand=True)
        domain_tab = ttk.Frame(tabs, padding=5)
        tabs.add(domain_tab, text="CSP domains / values")
        self.domain_grid = DomainGrid(domain_tab)
        self.domain_grid.pack(anchor="n")
        self.shared_board = None
        if use_shared_board:
            from sudoku.ui.board_view import BoardView
            board_tab = ttk.Frame(tabs, padding=5)
            tabs.add(board_tab, text="Sudoku board")
            self.shared_board = BoardView(board_tab, editable=False)
            self.shared_board.pack(fill="both", expand=True)
        ttk.Label(right, text="Causal arc-consistency tree", font=("TkDefaultFont", 12, "bold")).pack(anchor="w", pady=(2, 6))
        tree_box = ttk.Frame(right)
        tree_box.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(tree_box, columns=("removed", "remaining"), show="tree headings")
        self.tree.heading("#0", text="Given / reduction (source → target)")
        self.tree.heading("removed", text="Removed")
        self.tree.heading("remaining", text="Target domain")
        self.tree.column("#0", width=245, minwidth=160)
        self.tree.column("removed", width=70, minwidth=60, stretch=False)
        self.tree.column("remaining", width=150, minwidth=100)
        sy = ttk.Scrollbar(tree_box, orient="vertical", command=self.tree.yview)
        sx = ttk.Scrollbar(tree_box, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=sy.set, xscrollcommand=sx.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        sy.grid(row=0, column=1, sticky="ns")
        sx.grid(row=1, column=0, sticky="ew")
        tree_box.rowconfigure(0, weight=1)
        tree_box.columnconfigure(0, weight=1)
        detail_label = tk.Label(self, textvariable=self.detail, bg=BG, fg=INK, anchor="w", justify="left",
                 wraplength=950)
        tk.Label(self, textvariable=self.status, bg=INK, fg="white", padx=10, pady=8,
                 anchor="w", justify="left", wraplength=950).pack(fill="x", side="bottom")
        detail_label.pack(fill="x", side="bottom", pady=(10, 2))
        body.pack(fill="both", expand=True)

    def set_puzzle(self, board: Board):
        self.pause()
        self.initial = board.copy()
        self.givens = {cell for cell in CELLS if board[cell]}
        self.result = None
        self.reset()
        self.status.set(f"Ready • {len(self.givens)} givens • 1,620 directed arcs")

    def load_sample(self, name=None):
        self.set_puzzle(Board.from_file(EXAMPLES / f"{name or self.difficulty.get()}.txt"))

    def generate_puzzle(self):
        self.pause()
        try:
            self.set_puzzle(generate(self.difficulty.get(), require_ac3=True))
        except NotImplementedError:
            self.status.set("Random generation belongs to Person B and is not implemented yet. Use Load sample.")
        except (ValueError, RuntimeError) as exc:
            messagebox.showerror("Could not generate puzzle", str(exc), parent=self)

    def open_board(self):
        self.pause()
        path = filedialog.askopenfilename(parent=self, filetypes=[("Sudoku text", "*.txt"), ("All files", "*")])
        if path:
            try:
                self.set_puzzle(Board.from_file(path))
            except (ValueError, OSError) as exc:
                messagebox.showerror("Invalid file", str(exc), parent=self)

    def _draw(self, target=None, source=None):
        self.domain_grid.show(self.domains, self.givens, target=target, source=source)
        if self.shared_board is not None:
            board = self.initial.copy()
            for cell, domain in self.domains.items():
                if cell not in self.givens and len(domain) == 1:
                    board[cell] = next(iter(domain))
            self.shared_board.set_board(board, givens=self.givens)
            self.shared_board.highlight(target=target, source=source, conflicts=board.conflicts())

    def reset(self):
        self.pause()
        self.index = 0
        self.domains = init_domains(self.initial)
        self.tree.delete(*self.tree.get_children())
        for cell in sorted(self.givens):
            name = cell_name(cell)
            self.tree.insert("", "end", iid=f"g{name}", text=f"{name} = {self.initial[cell]} (given)",
                             values=("—", domain_text(self.domains[cell])))
        self._draw()
        self.detail.set("Initial domains: givens are singletons; empty cells contain digits 1–9.")
        self.status.set("Replay reset. Press Solve / Play or Next step.")

    def _prepare(self):
        if self.result is None:
            self.result = solve_with_ac3(self.initial)

    def _apply(self, step):
        self.domains[step.target] = set(step.after)
        parent = f"s{step.parent_id}" if step.parent_id is not None else f"g{cell_name(step.source)}"
        iid = f"s{step.id}"
        self.tree.insert(parent, "end", iid=iid,
                         text=f"#{step.id}  {cell_name(step.source)} → {cell_name(step.target)}",
                         values=(domain_text(step.removed), domain_text(step.after)))
        self.index += 1
        return iid

    def _advance(self):
        self._prepare()
        if self.index >= len(self.result.steps):
            self._show_summary()
            return False
        step = self.result.steps[self.index]
        iid = self._apply(step)
        self.tree.see(iid)
        self.tree.selection_set(iid)
        self._draw(step.target, step.source)
        self.detail.set(f"Revise({cell_name(step.target)}, {cell_name(step.source)}): "
                        f"{domain_text(step.before)} → {domain_text(step.after)}; "
                        f"source {domain_text(step.source_domain)}")
        self.status.set(f"Reduction {self.index} / {len(self.result.steps)}")
        if self.index == len(self.result.steps):
            self._show_summary()
            return False
        return True

    def _show_summary(self):
        result = self.result
        meanings = {"solved": "SOLVED — all 81 cells assigned", "stalled": "STALLED — fixed point; search may be needed",
                    "contradiction": "CONTRADICTION — empty domain; no solution"}
        self.status.set(f"{meanings[result.status]} • {result.arc_checks:,} arc checks • "
                        f"{len(result.steps)} reductions • {result.elapsed_seconds * 1000:.2f} ms solver time")

    def _tick(self):
        self._after_id = None
        if self._advance():
            self._after_id = self.after(self.speed.get(), self._tick)

    def play(self):
        if self._after_id is None:
            self._tick()

    def pause(self):
        if self._after_id is not None:
            self.after_cancel(self._after_id)
            self._after_id = None

    def next_step(self):
        self.pause()
        self._advance()

    def finish(self):
        self.pause()
        self._prepare()
        while self.index < len(self.result.steps):
            self._apply(self.result.steps[self.index])
        self._draw()
        self.detail.set("Final domains at the AC-3 fixed point, or first detected contradiction.")
        self._show_summary()

    def export(self):
        self.pause()
        self._prepare()
        directory = filedialog.askdirectory(parent=self)
        if directory:
            try:
                export_trace(Path(directory) / "ac3_trace.json", self.initial, self.result)
                export_tree(Path(directory) / "ac3_tree.dot", self.initial, self.result)
                self.status.set(f"Exported full solver trace and tree to {directory}")
            except OSError as exc:
                messagebox.showerror("Export failed", str(exc), parent=self)

    def destroy(self):
        self.pause()
        super().destroy()


def preview():
    """Independent Person A preview; final app entry point belongs to Person B."""
    root = tk.Tk()
    root.title("Sudoku CSP — Person A preview")
    root.geometry("1120x830")
    root.minsize(1000, 780)
    Mode1View(root, use_shared_board=False).pack(fill="both", expand=True)
    root.mainloop()


if __name__ == "__main__":
    preview()
