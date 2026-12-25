from tkinter import TclError, messagebox
from document import Grid


class Utility:
    def __init__(self, ui):
        self.ui = ui

    def copy_values(self):
        ui = self.ui
        if not ui.selection:
            return
        start, stop = ui.selection
        values = [f"{n:05d}" for n in ui.doc.words[start:stop]]
        cols = ui.grid.columns
        text = "\n".join(
            "\t".join(values[i : i + cols]) for i in range(0, len(values), cols)
        )
        ui.window.clipboard_clear()
        ui.window.clipboard_append(text)

    def paste_values(self):
        ui = self.ui
        try:
            if not ui.selection:
                raise ValueError("Select the first destination word.")
            values = ui.window.clipboard_get().split()
            ui.doc.edit(ui.selection[0], values)
        except (ValueError, TclError) as error:
            messagebox.showerror("Paste", str(error))
            return
        ui.refresh()

    def layout(self, columns=False):
        ui = self.ui
        try:
            ui.grid = (
                Grid(int(ui.entry.get()), ui.grid.shift)
                if columns
                else Grid(ui.grid.columns, int(ui.entry_position.get()))
            )
        except ValueError as error:
            messagebox.showerror("Layout", str(error))
            return
        ui.refresh()

    def undo(self):
        self.ui.doc.undo()
        self.ui.refresh()

    def redo(self):
        self.ui.doc.redo()
        self.ui.refresh()
