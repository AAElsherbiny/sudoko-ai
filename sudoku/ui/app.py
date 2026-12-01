"""Application window and mode navigation (Person B)."""
import tkinter as tk
from tkinter import messagebox, ttk

from sudoku.ui.mode1_view import Mode1View
from sudoku.ui.mode2_view import Mode2View


class HomeView(tk.Frame):
    """Simple start screen: choose a mode."""

    def __init__(self, master, on_mode1, on_mode2):
        super().__init__(master, bg="#f3f5f8")
        box = tk.Frame(self, bg="#f3f5f8")
        box.place(relx=0.5, rely=0.45, anchor="center")
        tk.Label(box, text="Sudoku CSP", font=("TkDefaultFont", 32, "bold"),
                 fg="#172b40", bg="#f3f5f8").pack()
        tk.Label(box, text="AC-3 arc consistency and backtracking", fg="#172b40",
                 bg="#f3f5f8").pack(pady=(0, 24))
        ttk.Button(box, text="Mode 1 — Watch AC-3 solve a puzzle", width=40,
                   command=on_mode1).pack(pady=6, ipady=8)
        ttk.Button(box, text="Mode 2 — Enter your own puzzle and solve it", width=40,
                   command=on_mode2).pack(pady=6, ipady=8)
        ttk.Button(box, text="Quit", width=40, command=master.destroy).pack(pady=6, ipady=8)


class App:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.frame: tk.Frame | None = None
        root.title("Sudoku CSP — AC-3 & Backtracking")
        root.geometry("1120x830")
        root.minsize(1000, 780)
        menu = tk.Menu(root)
        modes = tk.Menu(menu, tearoff=False)
        modes.add_command(label="Home", command=self.show_home)
        modes.add_command(label="Mode 1 — AC-3 visualization", command=self.show_mode1)
        modes.add_command(label="Mode 2 — Enter & solve", command=self.show_mode2)
        modes.add_separator()
        modes.add_command(label="Quit", command=root.destroy)
        menu.add_cascade(label="Mode", menu=modes)
        menu.add_command(label="About", command=lambda: messagebox.showinfo(
            "About", "Sudoku as a CSP: AC-3 arc consistency and backtracking.", parent=root))
        root.config(menu=menu)
        self.show_home()

    def _switch(self, factory):
        if self.frame is not None:
            self.frame.destroy()  # Mode1View cancels its scheduled animation here
        self.frame = factory(self.root)
        self.frame.pack(fill="both", expand=True)

    def show_home(self):
        self._switch(lambda root: HomeView(root, self.show_mode1, self.show_mode2))

    def show_mode1(self):
        self._switch(Mode1View)

    def show_mode2(self):
        self._switch(Mode2View)


def run_app() -> None:
    root = tk.Tk()
    App(root)
    root.mainloop()
