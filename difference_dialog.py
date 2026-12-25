import tkinter as tk
from tkinter import ttk


class DifferenceDialog:
    def __init__(self, ui):
        self.ui = ui
        self.window = None

    def differences_dialog(self):
        if self.window and self.window.winfo_exists():
            self.window.lift()
            return
        self.window = tk.Toplevel(self.ui.window)
        self.table = ttk.Treeview(
            self.window, columns=("Index", "Original", "Edited"), show="headings"
        )
        for key in self.table["columns"]:
            self.table.heading(key, text=key)
            self.table.column(key, width=100)
        scroll = ttk.Scrollbar(self.window, command=self.table.yview)
        scroll.pack(side="right", fill="y")
        self.table.configure(yscrollcommand=scroll.set)
        self.table.pack(fill="both", expand=True)
        self.table.bind("<Double-1>", self.highlight_difference)
        self.refresh(self.ui.doc.differences())

    def refresh(self, changes):
        if self.window and self.window.winfo_exists():
            self.window.title(f"Differences: {len(changes)}")
            self.table.delete(*self.table.get_children())
            for index, old, new in changes:
                self.table.insert(
                    "",
                    "end",
                    iid=str(index),
                    values=(index, f"{old:05d}", f"{new:05d}"),
                )

    def highlight_difference(self, event):
        row = self.table.identify_row(event.y)
        if row:
            self.ui.jump(int(row))
