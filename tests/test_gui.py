import sys
from types import SimpleNamespace
from tkinter import Tk, messagebox, simpledialog

import pytest

import text_view
from document import Grid, encode
from ui import LinOLS
from value_dialog import calculate


@pytest.fixture
def ui(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    root = Tk(className="LinOLS")
    errors = []
    root.report_callback_exception = lambda typ, error, tb: errors.append(error)
    app = LinOLS(root)
    root.update()
    monkeypatch.setattr(messagebox, "showerror", lambda *a, **kw: None)
    monkeypatch.setattr(messagebox, "showinfo", lambda *a, **kw: None)
    monkeypatch.setattr(messagebox, "askyesno", lambda *a: True)
    monkeypatch.setattr(simpledialog, "askstring", lambda *a: "test")
    yield app
    if root.children:
        root.update()
        root.destroy()
    assert not errors


def load(ui, path, monkeypatch, data):
    path.write_bytes(data)
    monkeypatch.setattr(text_view, "choose", lambda *args: path)
    ui.text_view_.open_file()
    ui.window.update()


@pytest.mark.parametrize("mode", ["low_high", "high_low"])
def test_layout_save(ui, tmp_path, monkeypatch, mode):
    raw = encode([0, 1, 65535, 5, 7], "little" if mode == "low_high" else "big")
    ui.text_view_.change_display_mode(mode)
    load(ui, tmp_path / "in.bin", monkeypatch, raw)
    target = tmp_path / "out"
    monkeypatch.setattr(text_view, "choose", lambda *a: target)
    for cols, shift in [(2, 1), (3, 2), (20, 0)]:
        for entry, value, columns in [
            (ui.entry, cols, True),
            (ui.entry_position, shift, False),
        ]:
            entry.delete(0, "end")
            entry.insert(0, str(value))
            ui.utility.layout(columns)
        assert ui.grid == Grid(cols, shift)
        ui.text_view_.save_file()
        assert target.with_suffix(".bin").read_bytes() == raw
        assert ui.text_widget.get("1.0", "end").split() == [
            "00000",
            "00001",
            "65535",
            "00005",
            "00007",
        ]
    for entry, value, columns in [(ui.entry, 0, True), (ui.entry_position, 20, False)]:
        entry.delete(0, "end")
        entry.insert(0, str(value))
        ui.utility.layout(columns)
        assert ui.grid == Grid()
    target = tmp_path / "out"
    monkeypatch.setattr(text_view, "choose", lambda *a: target)
    ui.text_view_.save_file()
    assert target.with_suffix(".bin").read_bytes() == raw


def test_cancellation(ui, tmp_path, monkeypatch):
    load(ui, tmp_path / "original", monkeypatch, bytes(6))
    ui.doc.edit(1, [42])
    ui.refresh()
    before = ui.text_widget.get("1.0", "end")
    monkeypatch.setattr(text_view, "choose", lambda *a: None)
    ui.text_view_.open_file()
    ui.file_import.import_file()
    ui.text_view_.save_file()
    assert ui.doc.dirty
    other = tmp_path / "other"
    monkeypatch.setattr(text_view, "choose", lambda *a: other)
    other.write_bytes(b"x")
    ui.text_view_.open_file()
    other.write_bytes(bytes(4))
    ui.file_import.import_file()
    monkeypatch.setattr(messagebox, "askyesno", lambda *a: False)
    ui.text_view_.open_file()
    ui.exit_app()
    out = other.with_suffix(".bin")
    out.write_bytes(b"existing")
    ui.text_view_.save_file()
    assert out.read_bytes() == b"existing"
    assert ui.doc.words == (0, 42, 0)
    assert ui.text_widget.get("1.0", "end") == before
    assert ui.file_path.name == "original"


def test_views(ui, tmp_path, monkeypatch):
    sentinel = tmp_path / "temp.bin"
    sentinel.write_bytes(b"keep")
    load(ui, tmp_path / "words", monkeypatch, bytes(2402))
    ui.grid = Grid(10, 3)
    ui.refresh()
    ui.select((0, 1))
    ui.window.update()
    ui.text_addons.edit_mode(None)
    entry = ui.text_widget.winfo_children()[0]
    entry.delete(0, "end")
    entry.insert(0, "7")
    ui.window.update()
    entry.focus_force()
    entry.event_generate("<Return>")
    ui.window.update()
    assert ui.doc.words[0] == 7
    ui.jump(1199)
    ui.window.clipboard_clear()
    ui.window.clipboard_append("8 70000")
    ui.utility.paste_values()
    assert ui.doc.words[-2:] == (0, 0)
    ui.window.clipboard_clear()
    ui.window.clipboard_append("8 9")
    ui.utility.paste_values()
    ui.diff_dialog.differences_dialog()
    ui.text_widget.yview_moveto(0)
    ui.window.update()
    assert ui.diff_dialog.table.get_children() == ("0", "1199", "1200")
    for index, value in [(0, 7), (1199, 8), (1200, 9)]:
        ui.find_dialog.find(str(value))
        assert ui.selection == (index, index + 1)
        assert ui.text_widget.index("sel.first") == ui.grid.position(index)
        ui.mode2d.draw_canvas()
        x = index - ui.current_frame
        assert ui.ax.lines[0].get_ydata()[x] == value
        ui.mode2d.on_canvas_click(SimpleNamespace(xdata=x))
        assert ui.selection == (index, index + 1)
    ui.utility.undo()
    assert ui.diff_dialog.table.get_children() == ("0",)
    assert ui.ax.lines[0].get_ydata()[-1] == 0
    ui.utility.redo()
    assert ui.ax.lines[0].get_ydata()[-1] == 9
    ui.mode2d.move(99999)
    assert ui.current_frame == ui.mode2d.limit
    ui.mode2d.move(-99999)
    assert ui.current_frame == 0
    ui.exit_app()
    assert sentinel.read_bytes() == b"keep"


def test_no_operator():
    with pytest.raises(ValueError):
        calculate([1], "", "3")


def test_bulk_and_byte_order(ui, tmp_path, monkeypatch):
    load(ui, tmp_path / "words", monkeypatch, encode([1, 100, 65535], "little"))
    ui.select((0, 3))
    with pytest.raises(ValueError):
        ui.doc.edit(0, calculate(ui.doc.words, "+", "1"))
    assert not ui.doc.dirty
    ui.doc.edit(0, calculate(ui.doc.words[:2], "%", "100"))
    data = ui.doc.data
    ui.text_view_.change_display_mode("high_low")
    assert ui.doc.data == data
    assert ui.doc.words == (512, 51200, 65535)
    assert ui.doc.dirty
    ui.utility.undo()
    assert ui.doc.words == (256, 25600, 65535)
    assert not ui.doc.dirty
    ui.utility.redo()
    assert ui.doc.data == data
    ui.mode2d.percentage(1)
    assert ui.current_frame == 0


def test_native_dialog_paths(monkeypatch, tmp_path):
    path = tmp_path / "échantillon 1.bin"
    monkeypatch.setattr(text_view.filedialog, "askopenfilename", lambda **kw: "")
    assert text_view.choose() is None
    monkeypatch.setattr(text_view.filedialog, "asksaveasfilename", lambda **kw: "")
    assert text_view.choose("example.bin") is None
    monkeypatch.setattr(text_view.filedialog, "askopenfilename", lambda **kw: str(path))
    assert text_view.choose() == path


@pytest.mark.skipif(sys.platform != "darwin", reason="Aqua only")
def test_mac_quit(ui, monkeypatch):
    ui.doc = text_view.BinaryDocument(bytes(2))
    ui.doc.edit(0, [2])
    monkeypatch.setattr(messagebox, "askyesno", lambda *args: False)
    ui.window.tk.call("tk::mac::Quit")
    assert ui.window.winfo_exists()
    assert ui.window.bind("<Command-o>")
    assert ui.text_widget.bind("<Command-c>")


@pytest.mark.skipif(sys.platform != "darwin", reason="Apple Silicon only")
def test_source_entrypoint(monkeypatch):
    import main
    from tkinter import Tk

    loop = Tk.mainloop

    def run(root):
        root.after(300, root.destroy)
        loop(root)

    monkeypatch.setattr(Tk, "mainloop", run)
    main.main()
