import tkinter as tk
from tkinter import messagebox


class TextAddons:
    def __init__(self, ui):
        self.ui = ui
        self.anchor = None

    def point(self, event):
        text = self.ui.text_widget
        return self.ui.grid.index(text.index(f"@{event.x},{event.y}"))

    def start_selection(self, event):
        self.anchor = self.point(event)
        self.ui.select(None)
        self.ui.text_widget.focus_set()
        return "break"

    def drag(self, event):
        text = self.ui.text_widget
        if event.y < 0 or event.y > text.winfo_height():
            text.yview_scroll(-1 if event.y < 0 else 1, "units")
        if self.anchor is not None:
            first, last = sorted((self.anchor, self.point(event)))
            text.tag_remove("sel", "1.0", "end")
            if last >= 0 and first < len(self.ui.doc.words):
                text.tag_add(
                    "sel",
                    self.ui.grid.position(max(0, first)),
                    self.ui.grid.position(min(last, len(self.ui.doc.words) - 1))
                    + " +5c",
                )
        return "break"

    def stop_drag(self, event):
        if self.anchor is not None:
            first, last = sorted((self.anchor, self.point(event)))
            first = max(0, first)
            end = min(len(self.ui.doc.words), last + 1)
            self.ui.select((first, end) if first < end else None)
            self.anchor = None
        return "break"

    def edit_mode(self, event):
        ui = self.ui
        if not ui.selection:
            return "break"
        start, stop = ui.selection
        if stop != start + 1:
            return "break"
        text = ui.text_widget
        pos = ui.grid.position(start)
        text.see(pos)
        box = text.bbox(pos)
        if not box:
            return "break"
        entry = tk.Entry(text, width=7)
        entry.insert(0, str(ui.doc.words[start]))
        entry.selection_range(0, "end")
        entry.place(x=box[0], y=box[1])
        entry.focus_set()
        entry.grab_set()

        def finish(event):
            value = entry.get()
            entry.destroy()
            text.focus_set()
            if event.keysym != "Escape":
                try:
                    ui.doc.edit(start, [value])
                except ValueError as error:
                    messagebox.showerror("Edit", str(error))
                    return
                ui.refresh()

        entry.bind("<Return>", finish)
        entry.bind("<Escape>", finish)
        entry.bind(
            "<Button-1>",
            lambda e: (
                finish(e)
                if not (
                    0 <= e.x < entry.winfo_width() and 0 <= e.y < entry.winfo_height()
                )
                else None
            ),
        )
        return "break"
