# LinOLS for Apple Silicon

LinOLS is a source-only macOS desktop editor for binary ECU data. It displays unsigned 16-bit words in a text grid and a linked Matplotlib plot. It does not calculate ECU checksums or flash devices. Keep a backup and verify exports independently.

## Run from Python source

Use an Apple Silicon Mac with an interactive desktop. Install the Python 3.12 macOS universal2 installer from [python.org](https://www.python.org/downloads/macos/), which includes Tk. Open a native Terminal session in the repository directory. The application requires the arm64 interpreter and will reject Rosetta or Intel Python.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
python -c 'import platform, tkinter; print(platform.machine(), tkinter.TkVersion)'
python -m pip install -r requirements-macos.txt
python main.py
```

The check should print `arm64` and a Tk version. If it prints `x86_64`, turn off “Open using Rosetta” for Terminal and create a fresh virtual environment using native Python. If Tk is missing, use the python.org installer. Subsequent launches need only `source .venv/bin/activate` and `python main.py`.

## Editing

- **File → Open** reads an even number of bytes. Choose Lo-Hi for little endian or Hi-Lo for big endian. Switching order reinterprets the current bytes and keeps undo history. The default is little endian.
- **Text** shows five decimal digits per word. Set 1–60 columns and a shift smaller than the column count. Blank leading cells affect only the display. Reduce the shift before reducing the column count if needed.
- Click a word or drag across a range. Press **E** for a single inline edit, Enter to commit or Escape to cancel. Press **%** or choose **Options → Value Changer** to assign, add or adjust by a percentage. Percentage results round to the nearest integer. Results must fit 0–65535.
- **Copy** formats selected words for a spreadsheet. Select the first destination word before **Paste**. Pasted whitespace-separated integers must fit the document. Undo and Redo apply to entire edits, including bulk changes and imports.
- **Options → Import** replaces the working values with an equal-length binary. **Difference** lists every changed word against the initially opened data, including after Save. Double-click a row to jump to its zero-based word index. Red text marks increases and blue marks decreases.
- **Find** searches the current values. **Text to 2D** brings a selection into the plot. Click the plot to select a word in Text. Single arrows move by a page, double arrows by 200 words. Enter a percentage and press **%** or adjust it with **−** and **+**. **Update** redraws from memory.
- **File → Save** suggests a filename using manufacturer, model and modification. Only the binary words are written. Saving confirms replacement of the final path and uses a temporary file in the destination directory. Opening another file or closing the window prompts if there are unsaved edits.

## Mac shortcuts

| Action | Shortcut |
|---|---|
| Open / Save to a chosen destination | ⌘O / ⌘S |
| Copy / Paste | ⌘C / ⌘V |
| Undo / Redo | ⌘Z / ⇧⌘Z |
| Find | ⌘F |
| Quit with unsaved-change check | ⌘Q |

## Architecture and testing

[document.py](document.py) owns original and edited words, saved bytes, undo/redo patches and display-coordinate conversion. The Tk interface refreshes the grid, differences and plot from the same model. [REPORT.md](REPORT.md) is a historical review of the previous Linux version.

Run `python -m pytest -v` from the active environment in a graphical session. [Apple Silicon CI](.github/workflows/macos.yml) checks arm64 Python and Aqua Tk, then exercises the source entry point, widgets and document logic. Dialog responses are simulated in automated tests.

For a manual check, open a disposable binary, edit a word, switch byte order, undo and redo. Cancel Save, then save to a new file and verify the changed offsets. Check that canceling ⌘Q retains an unsaved edit and that shrinking the window keeps the toolbar accessible.
