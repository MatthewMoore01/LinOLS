from tkinter import messagebox
import text_view


class FileImport:
    def __init__(self, ui):
        self.ui = ui

    def import_file(self):
        if not self.ui.file_path:
            messagebox.showwarning("Import", "Open a file first.")
            return
        try:
            path = text_view.choose()
            if path is None:
                return
            self.ui.doc.import_data(path.read_bytes())
        except (OSError, ValueError) as error:
            messagebox.showerror("Import", str(error))
            return
        self.ui.refresh()
