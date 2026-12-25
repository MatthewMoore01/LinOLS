import tkinter as tk
from tkinter import messagebox
from document import word


class Find_Dialog:
    def __init__(self, ui):
        self.ui = ui

    def find_dialog(self):
        window = tk.Toplevel(self.ui.window)
        window.title("Find")
        entry = tk.Entry(window)
        entry.grid(row=0, columnspan=3)
        entry.focus_set()
        for i, (name, step) in enumerate([("Previous", -1), ("Find", 0), ("Next", 1)]):
            tk.Button(
                window, text=name, command=lambda s=step: self.find(entry.get(), s)
            ).grid(row=1, column=i)

    def find(self, query, step=0):
        try:
            wanted = word(query)
        except ValueError as error:
            messagebox.showerror("Find", str(error))
            return
        ui = self.ui
        indices = range(len(ui.doc.words))
        if step and ui.selection:
            current = ui.selection[0]
            indices = indices[current + 1 :] if step > 0 else range(current - 1, -1, -1)
        for index in indices:
            if ui.doc.words[index] == wanted:
                ui.jump(index)
                return
        messagebox.showinfo("Find", "No further matches.")
