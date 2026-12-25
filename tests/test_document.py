import struct

import pytest

from document import BinaryDocument, Grid, decode, encode


@pytest.mark.parametrize("order,fmt", [("little", "<"), ("big", ">")])
def test_round_trip(tmp_path, order, fmt):
    raw = struct.pack(fmt + "5H", 0, 1, 65535, 256, 42)
    path = tmp_path / "in.bin"
    path.write_bytes(raw)
    doc = BinaryDocument(path.read_bytes(), order)
    assert doc.words == (0, 1, 65535, 256, 42)
    for grid in (Grid(2, 1), Grid(3, 2), Grid(1), Grid(60, 59)):
        assert grid.render(doc.words).split() == [
            "00000",
            "00001",
            "65535",
            "00256",
            "00042",
        ]
        for i in range(5):
            assert grid.index(grid.position(i)) == i
        doc.save(tmp_path / "out.bin")
        assert (tmp_path / "out.bin").read_bytes() == raw


@pytest.mark.parametrize("cols,shift", [(0, 0), (61, 0), (2, 2), (2, -1)])
def test_invalid_layout(cols, shift):
    with pytest.raises(ValueError):
        Grid(cols, shift)


def test_history():
    doc = BinaryDocument(bytes(6))
    doc.edit(2, ["7"])
    assert doc.differences() == [(2, 0, 7)]
    doc.set_order("big")
    assert doc.words == (0, 0, 1792)
    assert doc.dirty
    doc.undo()
    assert not doc.dirty
    doc.redo()
    assert doc.data == bytes(4) + b"\x07\x00"
    doc.import_data(bytes(6))
    assert not doc.dirty
    doc.undo()
    assert doc.words[-1] == 1792


def test_invalid_changes():
    doc = BinaryDocument(bytes(6))
    doc.edit(0, [3])
    for action in (
        lambda: doc.edit(0, [1, 65536]),
        lambda: doc.edit(2, [1, 2]),
        lambda: doc.edit(1, [-1]),
        lambda: doc.edit(0, ["abc"]),
        lambda: doc.import_data(bytes(2)),
        lambda: doc.import_data(bytes(8)),
        lambda: decode(bytes(3), "little"),
        lambda: encode([-1], "little"),
    ):
        with pytest.raises(ValueError):
            action()
        assert doc.words == (3, 0, 0)
    doc.undo()
    assert not doc.dirty


@pytest.mark.parametrize("failure", ["fsync", "replace"])
def test_failed_save(tmp_path, monkeypatch, failure):
    path = tmp_path / "out.bin"
    path.write_bytes(b"previous")
    doc = BinaryDocument(bytes(2))
    doc.edit(0, [1])

    def fail(*args):
        raise OSError("disk error")

    monkeypatch.setattr("document.os." + failure, fail)
    with pytest.raises(OSError):
        doc.save(path)
    assert path.read_bytes() == b"previous"
    assert list(tmp_path.iterdir()) == [path]
    assert doc.dirty and doc.words == (1,)


def test_partial_write(tmp_path, monkeypatch):
    import tempfile
    from unittest.mock import MagicMock

    path = tmp_path / "file.bin"
    path.write_bytes(b"original")
    doc = BinaryDocument(bytes(4))
    doc.edit(1, [1])

    def short_writer(**kwargs):
        stream = tempfile.NamedTemporaryFile(**kwargs)
        stream.write = MagicMock(return_value=1)
        return stream

    monkeypatch.setattr("document.NamedTemporaryFile", short_writer)
    with pytest.raises(OSError, match="Incomplete write"):
        doc.save(path)
    assert path.read_bytes() == b"original"
    assert doc.dirty and list(tmp_path.iterdir()) == [path]
