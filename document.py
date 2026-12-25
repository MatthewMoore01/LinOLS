"""Fixed-length binary documents. All indices count words, never display cells."""

import os
import struct
from dataclasses import dataclass
from pathlib import Path
from tempfile import NamedTemporaryFile


def word(value: str | int) -> int:
    if isinstance(value, str):
        value = int(value)
    if type(value) is not int or not 0 <= value <= 65535:
        raise ValueError("Enter an integer from 0 to 65535.")
    return value


def format_code(order: str, size: int) -> str:
    if order not in ("little", "big"):
        raise ValueError("Unknown byte order")
    return ("<" if order == "little" else ">") + f"{size}H"


def decode(data: bytes, order: str) -> tuple[int, ...]:
    if len(data) % 2:
        raise ValueError("Incomplete 16-bit word at the end of the file.")
    return struct.unpack(format_code(order, len(data) // 2), data)


def encode(words, order: str) -> bytes:
    return struct.pack(format_code(order, len(words)), *map(word, words))


def compare(original, edited):
    return [
        (i, a, b)
        for i, (a, b) in enumerate(zip(original, edited, strict=True))
        if a != b
    ]


@dataclass(frozen=True)
class Grid:
    columns: int = 20
    shift: int = 0

    def __post_init__(self):
        if not 1 <= self.columns <= 60 or not 0 <= self.shift < self.columns:
            raise ValueError(
                "Use 1–60 columns and a shift from 0 to columns minus one."
            )

    def position(self, index: int) -> str:
        row, col = divmod(index + self.shift, self.columns)
        return f"{row + 1}.{6 * col}"

    def index(self, position: str) -> int:
        row, char = map(int, position.split("."))
        return (row - 1) * self.columns + char // 6 - self.shift

    def render(self, words) -> str:
        cells = ["     "] * self.shift + [f"{n:05d}" for n in words]
        return "\n".join(
            " ".join(cells[i : i + self.columns])
            for i in range(0, len(cells), self.columns)
        )


class BinaryDocument:
    def __init__(self, data: bytes, order="little"):
        self.order = order
        self.original = self.words = decode(data, order)
        self._saved = data
        self._undo = []
        self._redo = []

    @property
    def data(self):
        return encode(self.words, self.order)

    @property
    def dirty(self):
        return self.data != self._saved

    def differences(self):
        return compare(self.original, self.words)

    def set_order(self, order):
        original = decode(encode(self.original, self.order), order)
        self.words = decode(self.data, order)
        self.original = original
        self.order = order

    def import_data(self, data):
        if len(data) != 2 * len(self.original):
            raise ValueError("Import must have the same byte length as the open file.")
        if data:
            self.edit(0, decode(data, self.order))

    def edit(self, start, values):
        new = tuple(map(word, values))
        end = start + len(new)
        if not new or start < 0 or end > len(self.words):
            raise ValueError("Edit must fit inside the document.")
        old = self.words[start:end]
        if old != new:
            # Byte patches remain valid when the display byte order changes.
            patch = (start, encode(old, self.order), encode(new, self.order))
            self.words = self.words[:start] + new + self.words[end:]
            self._undo.append(patch)
            self._redo.clear()

    def _restore(self, source, target, offset):
        if source:
            patch = source.pop()
            start = patch[0]
            values = decode(patch[offset], self.order)
            self.words = self.words[:start] + values + self.words[start + len(values) :]
            target.append(patch)

    def undo(self):
        self._restore(self._undo, self._redo, 1)

    def redo(self):
        self._restore(self._redo, self._undo, 2)

    def save(self, path):
        path = Path(path)
        data = self.data
        if len(data) != 2 * len(self.original):
            raise ValueError("Document size changed.")
        temp = NamedTemporaryFile(dir=path.parent, delete=False)
        try:
            with temp:
                if temp.write(data) != len(data):
                    raise OSError("Incomplete write")
                temp.flush()
                os.fsync(temp.fileno())
            os.replace(temp.name, path)
        finally:
            Path(temp.name).unlink(missing_ok=True)
        self._saved = data
