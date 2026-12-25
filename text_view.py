from pathlib import Path
from tkinter import filedialog, messagebox, simpledialog

from document import BinaryDocument, Grid


def choose(filename=None):
    types = [("Binary files", "*.bin"), ("All files", "*")]
    if filename is None:
        result = filedialog.askopenfilename(filetypes=types)
    else:
        result = filedialog.asksaveasfilename(
            initialfile=filename, defaultextension=".bin", filetypes=types
        )
    return Path(result) if result else None


class TextView:
    def __init__(self, ui):
        self.ui = ui

    def confirm_discard(self):
        return not self.ui.doc.dirty or messagebox.askyesno(
            "Unsaved changes", "Discard unsaved changes?"
        )

    def open_file(self):
        ui = self.ui
        try:
            path = choose()
            if path is None:
                return
            candidate = BinaryDocument(path.read_bytes(), ui.doc.order)
        except (OSError, ValueError) as error:
            messagebox.showerror("Open", str(error))
            return
        if not self.confirm_discard():
            return
        ui.doc = candidate
        ui.file_path = path
        ui.grid = Grid(ui.grid.columns)
        ui.current_frame = 0
        ui.refresh(reset=True)

    def change_display_mode(self, mode):
        self.ui.doc.set_order("little" if mode == "low_high" else "big")
        self.ui.refresh()

    def save_file(self):
        ui = self.ui
        if not ui.file_path:
            messagebox.showwarning("Save", "Open a file first.")
            return
        labels = []
        for field in ("Manufacturer", "Model", "Modification"):
            value = simpledialog.askstring("Save", f"Enter {field}:")
            if not value:
                return
            labels.append(value.replace("/", "_"))
        try:
            path = choose("LinOLS_" + "_".join(labels) + ".bin")
            if path is None:
                return
            # Aqua confirms the selected path. Only re-confirm a changed destination.
            selected = path
            if path.suffix.lower() != ".bin":
                path = Path(str(path) + ".bin")
            if (
                path != selected
                and (path.exists() or path.is_symlink())
                and not messagebox.askyesno("Overwrite", f"Replace {path}?")
            ):
                return
            ui.doc.save(path)
        except (OSError, ValueError) as error:
            messagebox.showerror("Save", str(error))
            return
        messagebox.showinfo("Saved", str(path))
