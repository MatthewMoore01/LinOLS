from tkinter import (
    NSEW,
    BOTH,
    END,
    LEFT,
    RIGHT,
    W,
    E,
    Y,
    YES,
    Frame,
    Menu,
    Scrollbar,
    Text,
    ttk,
)
from customtkinter import CTkFrame, CTkButton, CTkEntry, CTkLabel
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from document import BinaryDocument, Grid


class LinOLS:
    def __init__(self, window):
        from text_view import TextView
        from Module_2D import Mode2D
        from Utilities import Utility
        from find_dialog import Find_Dialog
        from File_Import import FileImport
        from difference_dialog import DifferenceDialog
        from value_dialog import ValueDialog
        from text_addons import TextAddons

        self.window = window
        window.title("LinOLS")

        width = min(1400, int(window.winfo_screenwidth() * 0.92))
        height = min(850, int(window.winfo_screenheight() * 0.8))
        window.geometry(f"{width}x{height}")
        window.minsize(min(width, 760), min(height, 420))

        self.text_view_ = TextView(self)
        self.mode2d = Mode2D(self)
        self.utility = Utility(self)
        self.find_dialog = Find_Dialog(self)
        self.file_import = FileImport(self)
        self.diff_dialog = DifferenceDialog(self)
        self.value_dial = ValueDialog(self)
        self.text_addons = TextAddons(self)

        self.file_path = None
        self.doc = BinaryDocument(b"")
        self.grid = Grid()
        self.selection = None
        self.current_frame = 0
        window.config(bg="#333")

        window.option_add("*Font", "TkDefaultFont")

        self.notebook = ttk.Notebook(window)
        style = ttk.Style()
        style.configure("TNotebook", background="#333")
        style.configure("TNotebook.Tab", background="#333", foreground="white")
        style.map("TNotebook.Tab", background=[("selected", "#555")])
        self.notebook.pack(fill=BOTH, expand=YES, padx=10, pady=10)

        self.setup_ui()

    def setup_ui(self):
        tab1 = Frame(self.notebook, bg="#333")
        self.notebook.add(tab1, text=" Text ")

        text_frame = Frame(tab1, bg="#333")
        text_frame.grid(row=0, column=0, padx=5, pady=5, sticky=NSEW)

        self.text_widget = Text(
            text_frame,
            bg="#333333",
            bd=0,
            highlightthickness=0,
            fg="white",
            font="TkFixedFont",
        )
        horizontal = Scrollbar(
            text_frame, orient="horizontal", command=self.text_widget.xview
        )
        horizontal.pack(side="bottom", fill="x")
        self.text_widget.configure(xscrollcommand=horizontal.set)
        self.text_widget.pack(side=LEFT, fill=BOTH, expand=True)
        self.text_widget.configure(
            insertbackground="white",
            state="disabled",
            wrap="none",
            exportselection=False,
        )

        self.scroll_bar = Scrollbar(
            text_frame, command=self.text_widget.yview, bg="#333"
        )
        self.scroll_bar.pack(side=RIGHT, fill=Y)

        toolbar = Frame(tab1, bg="#333")
        toolbar.grid(row=1, column=0)
        buttons_frame = CTkFrame(toolbar, fg_color="#333")
        buttons_frame.grid(row=1, column=0, padx=5, pady=5, sticky=W)

        center_frame_left = CTkFrame(toolbar, fg_color="#333")
        center_frame_left.grid(row=1, column=1, pady=5)

        center_frame = CTkFrame(toolbar, fg_color="#333")
        center_frame.grid(row=1, column=2, pady=5)

        dec16_low_high = CTkButton(
            buttons_frame,
            text="16-bit Lo-Hi",
            width=6,
            hover_color="#555",
            fg_color="#444",
            text_color="white",
            command=lambda: self.text_view_.change_display_mode("low_high"),
        )
        dec16_low_high.grid(row=0, column=0, padx=5, sticky="w")

        dec16_high_low = CTkButton(
            buttons_frame,
            text="16-bit Hi-Lo",
            width=6,
            hover_color="#555",
            fg_color="#444",
            text_color="white",
            command=lambda: self.text_view_.change_display_mode("high_low"),
        )
        dec16_high_low.grid(row=0, column=1, padx=5)

        self.selected_count_label = CTkButton(
            center_frame_left,
            text="Selected: 0",
            width=100,
            hover_color="#555",
            fg_color="#444",
            text_color="white",
        )
        self.selected_count_label.grid(row=0, column=0, padx=5)

        button_2d = CTkButton(
            center_frame_left,
            text="Text to 2D",
            hover_color="#555",
            width=100,
            command=self.mode2d.text_to_2d,
            fg_color="#444",
            text_color="white",
        )
        button_2d.grid(row=0, column=1, padx=5)

        """COLUMNS FRAME"""
        columns_frame = CTkFrame(
            center_frame, border_color="#555", border_width=1, fg_color="#333"
        )
        columns_frame.grid(row=0, column=0, padx=5)

        label_col = CTkLabel(
            columns_frame,
            text="Col:",
            width=3,
            height=2,
            fg_color="#333",
            text_color="white",
        )
        label_col.grid(row=0, column=0, padx=5, pady=3)

        self.entry = CTkEntry(
            columns_frame, fg_color="#555", text_color="white", width=48
        )
        self.entry.grid(row=0, column=1, padx=5, pady=3)
        self.entry.insert(END, str(self.grid.columns))

        apply_columns = CTkButton(
            columns_frame,
            text="Apply",
            width=6,
            hover_color="#555",
            command=lambda: self.utility.layout(True),
            fg_color="#444",
            text_color="white",
        )
        apply_columns.grid(row=0, column=2, padx=5, pady=3)

        """SHIFT FRAME"""
        shift_frame = CTkFrame(
            center_frame, border_color="#555", border_width=1, fg_color="#333"
        )
        shift_frame.grid(row=0, column=1, padx=5)

        label_shift = CTkLabel(
            shift_frame,
            text="Shift:",
            width=3,
            height=2,
            fg_color="#333",
            text_color="white",
        )
        label_shift.grid(row=0, column=0, padx=5, pady=3)

        self.entry_position = CTkEntry(
            shift_frame, fg_color="#555", text_color="white", width=48
        )
        self.entry_position.grid(row=0, column=1, padx=5, pady=3)
        self.entry_position.insert(0, "00")

        apply_position = CTkButton(
            shift_frame,
            text="Apply",
            width=6,
            hover_color="#555",
            fg_color="#444",
            text_color="white",
            command=self.utility.layout,
        )
        apply_position.grid(row=0, column=2, padx=5, pady=3)

        """EDIT BUTTONS"""
        edit_buttons = CTkFrame(toolbar, fg_color="#333")
        edit_buttons.grid(row=1, column=3, padx=5, pady=5, sticky=E)

        copy_button = CTkButton(
            edit_buttons,
            text="Copy",
            hover_color="#555",
            width=6,
            command=self.utility.copy_values,
            fg_color="#444",
            text_color="white",
        )
        copy_button.grid(row=0, column=1, padx=5, sticky=E)

        paste_button = CTkButton(
            edit_buttons,
            text="Paste",
            hover_color="#555",
            width=6,
            command=self.utility.paste_values,
            fg_color="#444",
            text_color="white",
        )
        paste_button.grid(row=0, column=2, padx=5, sticky=E)

        undo = CTkButton(
            edit_buttons,
            text="Undo",
            hover_color="#555",
            width=6,
            command=self.utility.undo,
            fg_color="#444",
            text_color="white",
        )
        undo.grid(row=0, column=3, padx=5, sticky=E)

        redo = CTkButton(
            edit_buttons,
            text="Redo",
            hover_color="#555",
            width=6,
            command=self.utility.redo,
            fg_color="#444",
            text_color="white",
        )
        redo.grid(row=0, column=4, padx=5, sticky=E)

        self.text_widget.config(yscrollcommand=self.scroll_bar.set)

        tab2 = CTkFrame(self.notebook, fg_color="#333")
        self.notebook.add(tab2, text=" 2D ")

        self.fig = Figure(figsize=(8, 6), dpi=100)
        self.ax = self.fig.subplots()

        self.fig.patch.set_facecolor("#333")
        self.ax.set_facecolor("#333")
        self.ax.tick_params(axis="x", colors="white")
        self.ax.tick_params(axis="y", colors="white")

        self.fig.subplots_adjust(left=0, right=1, top=1, bottom=0)

        self.canvas = FigureCanvasTkAgg(self.fig, master=tab2)
        self.canvas.get_tk_widget().grid(
            row=0, column=0, rowspan=1, padx=0, pady=0, sticky="nsew"
        )

        self.canvas.get_tk_widget().config(highlightthickness=0)

        self.canvas.mpl_connect("button_press_event", self.mode2d.on_canvas_click)

        tab2.grid_rowconfigure(0, weight=1)
        tab2.grid_columnconfigure(0, weight=1)

        plotbar = Frame(tab2, bg="#333")
        plotbar.grid(row=1, column=0)
        navigation_buttons_frame = CTkFrame(plotbar, fg_color="#333")
        navigation_buttons_frame.grid(row=1, column=0, pady=5, sticky=W)

        update_frame = CTkFrame(plotbar, fg_color="#333")
        update_frame.grid(row=1, column=1, padx=5)

        center_frame_2d_spacing = CTkFrame(plotbar, fg_color="#333")
        center_frame_2d_spacing.grid(row=1, column=2, padx=5, pady=5)

        center_frame_2d = CTkFrame(plotbar, fg_color="#333")
        center_frame_2d.grid(row=1, column=3, padx=5, pady=5)

        right_frame_2d = CTkFrame(plotbar, fg_color="#333")
        right_frame_2d.grid(row=1, column=4, padx=5, pady=5, sticky=E)

        prev_button = CTkButton(
            navigation_buttons_frame,
            text="<",
            hover_color="#555",
            width=60,
            command=lambda: self.mode2d.move(-self.mode2d.size),
            fg_color="#444",
            text_color="white",
        )
        prev_button.grid(row=0, column=0, padx=5)

        fast_backwards_button = CTkButton(
            navigation_buttons_frame,
            text="<<",
            hover_color="#555",
            width=60,
            command=lambda: self.mode2d.move(-200),
            fg_color="#444",
            text_color="white",
        )
        fast_backwards_button.grid(row=0, column=1, padx=5)

        next_button = CTkButton(
            right_frame_2d,
            text=">",
            hover_color="#555",
            width=60,
            command=lambda: self.mode2d.move(self.mode2d.size),
            fg_color="#444",
            text_color="white",
        )
        next_button.grid(row=0, column=1, padx=5)

        fast_forward_button = CTkButton(
            right_frame_2d,
            text=">>",
            hover_color="#555",
            width=60,
            command=lambda: self.mode2d.move(200),
            fg_color="#444",
            text_color="white",
        )
        fast_forward_button.grid(row=0, column=0, padx=5)

        load_and_update_button = CTkButton(
            update_frame,
            text="Update",
            hover_color="#555",
            width=100,
            command=self.mode2d.draw_canvas,
            fg_color="#444",
            text_color="white",
        )
        load_and_update_button.grid(row=0, column=0, padx=5)

        self.text_value = CTkButton(
            update_frame,
            text="Value: 00000",
            hover_color="#555",
            width=100,
            fg_color="#444",
            text_color="white",
        )
        self.text_value.grid(row=0, column=2, padx=5)

        update_percentage = CTkButton(
            center_frame_2d_spacing,
            text="%",
            hover_color="#555",
            width=6,
            command=self.mode2d.percentage,
            fg_color="#444",
            text_color="white",
        )
        update_percentage.grid(row=0, column=0, padx=5)

        percent_minus = CTkButton(
            center_frame_2d,
            text="-",
            width=3,
            hover_color="#555",
            command=lambda: self.mode2d.percentage(-1),
            fg_color="#444",
            text_color="white",
        )
        percent_minus.grid(row=0, column=0, padx=5)

        self.percentage_entry = CTkEntry(
            center_frame_2d, width=48, fg_color="#555", text_color="white"
        )
        self.percentage_entry.grid(row=0, column=1, padx=5)
        self.percentage_entry.insert(END, "00")

        percent_plus = CTkButton(
            center_frame_2d,
            text="+",
            width=3,
            hover_color="#555",
            command=lambda: self.mode2d.percentage(1),
            fg_color="#444",
            text_color="white",
        )
        percent_plus.grid(row=0, column=2, padx=5)

        tab1.grid_rowconfigure(0, weight=1)
        tab1.grid_columnconfigure(0, weight=1)

        menu_bar = Menu(self.window, bg="#333", fg="white")
        self.window.config(menu=menu_bar)
        file_menu = Menu(menu_bar, tearoff=0, bg="#333", fg="white")
        menu_bar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Open", command=self.text_view_.open_file)
        file_menu.add_command(label="Save", command=self.text_view_.save_file)

        options_menu = Menu(menu_bar, tearoff=0, bg="#333", fg="white")
        menu_bar.add_cascade(label="Options", menu=options_menu)
        options_menu.add_command(label="Find", command=self.find_dialog.find_dialog)
        options_menu.add_command(label="Import", command=self.file_import.import_file)
        options_menu.add_command(
            label="Difference", command=self.diff_dialog.differences_dialog
        )
        options_menu.add_command(
            label="Value Changer", command=self.value_dial.value_dialog
        )

        self.text_widget.bind("<Button-1>", self.text_addons.start_selection)
        self.text_widget.bind("<ButtonRelease-1>", self.text_addons.stop_drag)
        self.text_widget.bind("<B1-Motion>", self.text_addons.drag)
        self.text_widget.bind("<percent>", self.value_dial.value_dialog)
        for key in ("e", "E"):
            self.text_widget.bind(key, self.text_addons.edit_mode)
        groups = (buttons_frame, center_frame_left, center_frame, edit_buttons)
        toolbar.update_idletasks()
        wide = sum(group.winfo_reqwidth() + 12 for group in groups)

        def fit_toolbar(event):
            columns = 4 if event.width >= wide else 2
            for i, group in enumerate(groups):
                group.grid_configure(row=i // columns, column=i % columns)

        tab1.bind("<Configure>", fit_toolbar)
        self.window.protocol("WM_DELETE_WINDOW", self.exit_app)
        if self.window.tk.call("tk", "windowingsystem") == "aqua":
            self.window.createcommand("tk::mac::Quit", self.exit_app)
            self.install_commands(menu_bar, file_menu, options_menu)
        self.refresh()

    def install_commands(self, menu_bar, file_menu, options_menu):
        edit = Menu(menu_bar, tearoff=False)
        menu_bar.insert_cascade(1, label="Edit", menu=edit)

        def shortcut(key, command):
            def invoke(event):
                command()
                return "break"

            self.window.bind(f"<Command-{key}>", invoke)

        for menu, label, key, action in (
            (file_menu, "Open", "o", self.text_view_.open_file),
            (file_menu, "Save", "s", self.text_view_.save_file),
            (options_menu, "Find", "f", self.find_dialog.find_dialog),
        ):
            menu.entryconfigure(label, accelerator="Command+" + key.upper())
            shortcut(key, action)

        for label, key, action in (
            ("Undo", "z", self.utility.undo),
            ("Redo", "Shift-Z", self.utility.redo),
            ("Copy", "c", self.utility.copy_values),
            ("Paste", "v", self.utility.paste_values),
        ):
            # Leave native Entry editing shortcuts alone while typing.
            def invoke(event=None, action=action, label=label):
                focus = self.window.focus_get()
                if focus is not None and focus.winfo_class() in ("Entry", "TEntry"):
                    if event is None:
                        focus.event_generate(f"<<{label}>>")
                    return
                action()
                return "break"

            edit.add_command(
                label=label,
                accelerator="Command+" + key.replace("-", "+").title(),
                command=invoke,
            )
            sequence = f"<Command-{key}>"
            self.text_widget.bind(sequence, invoke)
            self.window.bind(sequence, invoke)

    def refresh(self, reset=False):
        self.window.title(
            f"LinOLS — {self.file_path.name} ({self.doc.order}-endian)"
            if self.file_path
            else "LinOLS"
        )
        text = self.text_widget
        scroll = 0 if reset else text.yview()[0]
        for entry, value in [
            (self.entry, self.grid.columns),
            (self.entry_position, self.grid.shift),
        ]:
            entry.delete(0, END)
            entry.insert(0, str(value))
        text.configure(state="normal")
        text.delete("1.0", END)
        text.insert("1.0", self.grid.render(self.doc.words))
        text.configure(state="disabled")
        changes = self.doc.differences()
        self.diff_dialog.refresh(changes)
        text.tag_configure("increase", foreground="#ed7d80")
        text.tag_configure("decrease", foreground="#65a1e6")
        for index, old, new in changes:
            pos = self.grid.position(index)
            text.tag_add("increase" if new > old else "decrease", pos, pos + " +5c")
        text.yview_moveto(scroll)
        if reset:
            text.xview_moveto(0)
            text.mark_set("insert", "1.0")
        self.select(None if reset else self.selection, reveal=False)

    def select(self, selection, reveal=True):
        self.selection = selection
        text = self.text_widget
        text.tag_remove("sel", "1.0", END)
        count = 0
        if selection:
            start, stop = selection
            count = stop - start
            pos = self.grid.position(start)
            text.mark_set("insert", pos)
            text.tag_add("sel", pos, self.grid.position(stop - 1) + " +5c")
            if reveal:
                text.see(pos)
        self.selected_count_label.configure(text=f"Selected: {count}")
        self.mode2d.draw_canvas()

    def jump(self, index):
        self.current_frame = index
        self.select((index, index + 1))

    def exit_app(self, event=None):
        if self.text_view_.confirm_discard():
            self.window.destroy()
