# LinOLS

LinOLS is a Linux desktop editor for binary ECU data. It displays unsigned 16-bit words in a text grid and a linked Matplotlib plot. It does not calculate ECU checksums or flash devices. Keep a backup and verify edited files independently.

**Use a tested CI artifact or run from source.** The historical [executable/LinOLS](executable/LinOLS) is a legacy, unverified build. Its last tracked change was in `d22404f305660a6adef14e21a5834b5e4567205f`. Its actual source revision is unknown. Its SHA-256 is `568476a78d5acadafa9dc9f5e72a47e27f61b89c7e038a3b789473d3cb37880b`.

## Run from source

CI targets Ubuntu 24.04 x86-64 with Python 3.12. From the repository root on Ubuntu, install the system packages and create a virtual environment.

```bash
sudo apt-get update
sudo apt-get install python3.12-venv python3-tk zenity
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-linux.txt
python main.py
```

The pinned environment includes test and build tools. For a runtime-only install, use `python -m pip install .` in the virtual environment and start with `python -m main`. Tk and Zenity are system dependencies in both cases.

## Editing

- **File → Open** reads an even number of bytes. Choose Lo-Hi for little endian or Hi-Lo for big endian. Switching order reinterprets the current bytes and keeps undo history. The default is little endian.
- **Text** shows five decimal digits per word. Set 1–60 columns and a shift smaller than the column count. Blank leading cells affect only the display. Reduce the shift before reducing the column count if needed.
- Click a word or drag across a range. Press **E** for a single inline edit, Enter to commit or Escape to cancel. Press **%** or choose **Options → Value Changer** to assign, add or adjust by a percentage. Percentage results round to the nearest integer. Results must fit 0–65535.
- **Copy** formats selected words for a spreadsheet. Select the first destination word before **Paste**. Pasted whitespace-separated integers must fit the document. Undo and Redo apply to entire edits, including bulk changes and imports.
- **Options → Import** replaces the working values with an equal-length binary. **Difference** lists every changed word against the initially opened data, including after Save. Double-click a row to jump to its zero-based word index. Red text marks increases and blue marks decreases.
- **Find** searches the current values. **Text to 2D** brings a selection into the plot. Click the plot to select a word in Text. Single arrows move by a page, double arrows by 200 words. Enter a percentage and press **%** or adjust it with **−** and **+**. **Update** redraws from memory.
- **File → Save** suggests a filename using manufacturer, model and modification. Only the binary words are written. Saving confirms replacement of the final path and uses a temporary file in the destination directory. Opening another file or closing the window prompts if there are unsaved edits.

## Architecture and tests

[document.py](document.py) owns the original and edited words, saved bytes and undo/redo byte patches. It also provides conversion, comparison and display-coordinate functions without GUI dependencies. The Tk window dispatches edits and refreshes the grid, differences and plot from the same model. [REPORT.md](REPORT.md) records the original review and regression coverage.

With the pinned environment active, install Linux test tools and run the following checks.

```bash
sudo apt-get install xvfb xauth desktop-file-utils libglib2.0-bin binutils
python -m pytest -q tests/test_document.py
xvfb-run -a python -m pytest -q tests/test_gui.py
desktop-file-validate LinOLS.desktop
bash scripts/build.sh
xvfb-run -a python scripts/smoke_launcher.py
```

The widget tests use temporary binary fixtures and substitute dialog responses. The launcher test stages the built executable, icon and desktop entry in a private directory, launches via GIO and closes the window over X11. Run it on a fresh Xvfb display.

## Linux artifacts and installation

[GitHub Actions](.github/workflows/linux.yml) runs on pushes, pull requests and manual dispatches. After tests pass it builds the PyInstaller executable, checks the staged launcher and uploads an archive named for the checked-out revision. It does not publish releases. Download the artifact for the desired run, unzip it and extract the tar archive.

```bash
tar -xzf LinOLS-linux-x86_64.tar.gz
cat LinOLS.json
sha256sum LinOLS
```

Compare the digest with `sha256` and the desired Git commit with `revision` in the manifest. CI requires `dirty` to be false. A local build under `dist/` with `dirty: true` contains uncommitted changes and cannot be identified by the commit alone. The manifest records platform, Python and installed package versions. Use a fresh pinned environment for release builds.

To install from the extracted archive on Linux with Zenity installed, run the following commands. They replace any existing installation at these paths.

```bash
sudo install -Dm755 LinOLS /usr/local/bin/LinOLS
sudo install -Dm644 LinOLS.json /usr/local/share/linols/LinOLS.json
sudo install -Dm644 icon.png /usr/local/share/icons/hicolor/512x512/apps/linols.png
sudo install -Dm644 LinOLS.desktop /usr/local/share/applications/LinOLS.desktop
gio launch /usr/local/share/applications/LinOLS.desktop
```
