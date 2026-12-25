import tkinter as tk
from tkinter import messagebox
from math import isfinite


def calculate(values, operator, operand):
    if operator == "=":
        return [int(operand)] * len(values)
    if operator == "+":
        return [n + int(operand) for n in values]
    if operator == "%":
        percent = float(operand)
        if isfinite(percent):
            return [round(n + n * percent / 100) for n in values]
    raise ValueError("Choose an operation and enter a finite number.")


class ValueDialog:
    def __init__(self, ui):
        self.ui = ui

    def value_dialog(self, event=None):
        ui = self.ui
        if not ui.selection:
            messagebox.showwarning("Value Changer", "Select words first.")
            return "break"
        start, stop = ui.selection
        window = tk.Toplevel(ui.window)
        window.title("Value Changer")
        window.transient(ui.window)
        window.grab_set()
        entry = tk.Entry(window)
        entry.grid(row=0, columnspan=3, padx=10, pady=10)
        entry.focus_set()
        operation = tk.StringVar(window)
        for i, op in enumerate(("=", "+", "%")):
            tk.Radiobutton(window, text=op, value=op, variable=operation).grid(
                row=1, column=i
            )

        def apply():
            try:
                new = calculate(ui.doc.words[start:stop], operation.get(), entry.get())
                ui.doc.edit(start, new)
            except (ValueError, OverflowError) as error:
                messagebox.showerror("Value Changer", str(error), parent=window)
                return
            window.destroy()
            ui.refresh()

        tk.Button(window, text="OK", command=apply).grid(row=2, columnspan=3)
        return "break"
