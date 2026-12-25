# LinOLS repository review

Reviewed commit `2bc16a7` · 16 tracked files · 10 Python modules

## Executive summary

LinOLS is a Linux desktop editor for binary files used in ECU tuning. Its text grid, numeric editing tools and linked plot make it possible to inspect and change raw values. The most important problem is that **display settings can change the bytes saved**. In a two-word example, setting the shift equal to the column count caused Save to write zero bytes. The Differences dialog can also omit changed words, so it cannot reliably verify an export.

Prioritize preserving the original word count, validating edits before changing the document and comparing every word. Until those safeguards are tested, keep an untouched original and independently check output length and changed offsets before using an export.

## Repository structure

The application is a flat collection of Python modules. Paths and line numbers below refer to the reviewed revision.

```text
LinOLS/
├── main.py                Tk entry point and event loop
├── ui.py                  LinOLS window, shared state, tabs, menus and bindings
├── text_view.py           Open, decode, format, switch byte order and save
├── File_Import.py         Import a comparison file and refresh data via temp.bin
├── Utilities.py           Clipboard, differences, grid layout, undo and redo
├── text_addons.py         Mouse selection, selection count and inline editing
├── value_dialog.py        Assign, add or apply a percentage to selected words
├── find_dialog.py         Search and step through matches
├── difference_dialog.py   Paired lists of changed and original values
├── Module_2D.py           Matplotlib plot, navigation and text highlighting
├── executable/LinOLS      Prebuilt x86-64 Linux ELF executable
├── LinOLS.desktop         Desktop launcher template
├── icon.png               512 × 512 application icon
├── README.md              Setup, PyInstaller build and usage instructions
├── LICENSE                GNU GPL version 3 text
└── .gitignore             Python environment, build and cache exclusions
```

## Purpose and data flow

The README describes advanced ECU mapping. The reviewed Python code operates on a flat sequence of unsigned 16-bit words. It contains no ECU-specific map definitions, checksum correction or device flashing logic. Manufacturer, model and modification supply a suggested filename. Save writes packed words without those labels.

```mermaid
flowchart LR
    A[main.py] --> B[LinOLS window]
    B --> C[TextView open]
    C --> D[Original words]
    D --> E[Editable text grid]
    I[FileImport] -->|replace grid| E
    F[Inline edits, paste and Value Changer] --> E
    D --> G[Utility comparison]
    E --> G
    G --> H[Difference dialog]
    E --> J[Find and 2D Update]
    J --> K[temp.bin]
    K --> L[Plot data]
    L --> M[Mode2D]
    M -->|highlight| E
    E --> N[TextView save]
    N --> O[Binary output]
```

- **Open** uses Zenity to select a file. Python's `struct` decodes little-endian words by default. The grid starts at 20 columns and prints five decimal digits per word. Switching byte order prompts before reloading the file from disk.
- **Edit and compare** supports single-cell edits, bulk operations, spreadsheet clipboard exchange and Tk undo/redo. Import replaces the working grid while keeping the initial words as the comparison baseline. Red marks increases and blue marks decreases.
- **Navigate** uses Find, the Difference dialog and a paged Matplotlib plot embedded in Tk. A plot click highlights text. The initial plot uses the opened words. Update refreshes the plotted values from the grid. The chart draws one series, labeled “Original Data” even when it contains edits (`Module_2D.py:16–26`).
- **Save** reads the grid again, skips the configured leading padding and packs the remaining words in the selected byte order. The grid, comparison results and chart can therefore represent different versions of the document.

## Coding conventions and quality

**Strengths.** The entry point is short and guarded by `__main__`. Most features have identifiable classes and descriptive snake_case methods. File operations use context managers, byte order is explicit, and Zenity receives argument lists. The byte-order warning is a useful example of explaining a destructive action before it happens.

**Conventions.** Four-space indentation and CapWords classes predominate. `Find_Dialog` and mixed-case filenames such as `File_Import.py` depart from the surrounding style. Long widget declarations, wildcard imports and sparse documentation make callback dependencies harder to follow. For example, `ui.py:271–273` uses `os` without importing it explicitly. It resolved in the installed environment through a wildcard import. Prefer explicit imports, consistent module names and type hints for word sequences and indices.

**State and coupling.** The window owns widgets, file data, plot position and comparison results (`ui.py:30–74`). Helpers retain a UI reference, accept it again in methods and construct more helpers inside callbacks (`Utilities.py:173–181`, `File_Import.py:55–62`). The same `current_values` field holds strings after rendering and integers during search. Four parallel dictionaries track each difference. Reuse the window's helpers and represent each difference with one record containing the word index, original and edited values.

**Duplication and responsiveness.** Open, Import and temporary refresh repeat binary conversion. Selection, search and plotting repeat assumptions about six character positions per cell. Editing a single word can split and convert the entire widget (`Utilities.py:184–189`). Full-grid rebuilding and per-cell tagging run on the GUI thread. Profile representative files before optimizing. Centralize conversion and index calculations first.

**Project support.** No tracked tests, CI workflow, dependency manifest or formatting configuration were present. The README lists Python, Tk, CustomTkinter, Matplotlib, Zenity and PyInstaller, but leaves two installation code fences open. The launcher points directly at `main.py`, which lacks a shebang and executable mode. Document an explicit interpreter or packaged executable in the launcher and record tested dependency versions and build steps.

## Findings by priority

High findings can silently change output, discard work or conceal edits. Medium findings interrupt workflows or undermine navigation. **Reproduced** means exercised through Python callbacks with synthetic data and mocked UI or file operations. **Static** means traced in source. No production files were used.

### High — Layout changes can truncate exports · Reproduced

`Utilities.py:191–218` stores the shift before checking whether it fits the grid. With two columns, two words and shift 2, no padding was inserted. `text_view.py:67–70,90–95` still removed two words and wrote an empty buffer. Opening a new document also leaves the old shift in place. Separately, column reflow counts rows using the unpadded length and slices off the shift twice for comparison (`Utilities.py:155–171`).

Keep padding exclusively in the renderer. Reject shifts outside the grid, reset layout offsets on load and verify the serialized length against the original before writing.

### High — Edits can silently substitute unintended numbers · Reproduced

In `text_addons.py:50–63`, integer conversion validates the input but the formatter receives the original string. Entering `7` produced `70000`, outside the unsigned word range. Entering `1` yields the valid but unintended `10000`. In `value_dialog.py:62–103`, a missing operator shows an error and continues with zero. A selected `00001` was replaced with `00000`. Paste also changes the widget before integer conversion (`Utilities.py:70–82`).

Parse and range-check all proposed values before applying any change. Format integers with `05d`, require an operator and return immediately on invalid input.

### High — Differences can omit edits or fail on shorter imports · Reproduced

`Utilities.py:85–118` uses complete rows for full comparisons. Comparing `[1, 2, 3]` with `[1, 2, 4]` at two columns reported no changes. A one-word replacement raised `IndexError` after the size warning. Import has already replaced the grid by then (`File_Import.py:43–58`). The visible-row path also clears all difference records before scanning only the viewport. The dialog reads those records directly (`difference_dialog.py:28–52`).

Validate lengths before replacing the grid. Compare by absolute word index, including the last partial row. Keep a complete difference list and limit only the highlighting work to visible rows.

### High — Canceling Open can discard edits · Reproduced

`text_view.py:11–34` enables import before selection succeeds. Canceling with a previous path caused the callback to reopen that path. It clears the widget before decoding. An odd-length input raised `struct.error` because the format expects whole word pairs. Import uses the same decoding pattern.

Return immediately on cancellation. Read and decode into local variables, handle file errors and incomplete words, and confirm replacement of unsaved changes before committing new state.

### High — Temporary and destination writes can overwrite existing files · Static

Find and Update call `temp_safe` (`find_dialog.py:33–35`, `Module_2D.py:142–147`). It opens the working directory's `temp.bin` for truncating writes and reads it back (`File_Import.py:19–33`). Exit removes that path (`ui.py:271–273`). An unrelated file or another instance's data could be lost. Save also appends `.bin` after Zenity's overwrite check and writes directly to the final path (`text_view.py:90–116`). The confirmed path can differ from the file overwritten, and a failed write can leave partial output.

Refresh in memory. Resolve the final filename before confirming overwrite, then write a unique temporary file in the destination directory and atomically replace the destination after a successful write.

### Medium — Zero columns clear the grid before division fails · Reproduced

`Utilities.py:135–158` accepts zero, updates shared state and clears the text before dividing by the column count. Applying zero raised `ZeroDivisionError`. Validate 1–60 columns and the existing shift together before modifying state or widgets.

### Medium — Plot navigation can leave the document · Static

`Module_2D.py:99–140` advances right by 200 without an upper bound. Percentage navigation can produce negative offsets for files shorter than a frame. Highlighting then indexes working values directly (`Module_2D.py:47–67`). Clamp offsets to valid positions, guard empty data and use one conversion between word indices and shifted grid coordinates.

## Recommended sequence and regression checks

1. **Protect data first.** Add regression tests for the reproduced cases. Require byte-identical open/save round trips in both byte orders with values 0, 1 and 65535, partial rows and multiple layout changes. Verify cancellation, invalid edits, mismatched imports and failed saves preserve previous data.
2. **Separate document state from presentation.** Keep original and edited integer sequences independent of Tk. Extract binary conversion, comparison and coordinate mapping into testable functions. Check that scrolling, search, undo/redo and plot refresh agree on every edited index.
3. **Make releases repeatable.** Add dependency metadata and CI for unit tests, then smoke-test the GUI and desktop launcher on Linux. Verify that Find and Update leave a pre-existing `temp.bin` untouched. Document how each executable corresponds to a source revision.

## Review limits

All ten Python modules passed syntax parsing. Targeted checks used mocked widgets, dialogs and file handles. Importing the UI succeeded with font and cache warnings in the review environment. The review did not exercise a live GUI, benchmark large files, run the bundled executable or validate output on an ECU. The regression checks above are recommendations for future changes.

## Remediation after the review

The preceding findings describe revision `2bc16a7`. The working tree now includes a Tk-independent document model and the following regression coverage. The legacy executable remains unverified and unchanged.

| Original finding | Implemented safeguard | Regression tests |
|---|---|---|
| Layout can truncate exports | Serialize fixed-length document words independently of the grid | [Round trips](tests/test_document.py) · [Layout and save](tests/test_gui.py) |
| Edits substitute unintended numbers | Validate the entire operation and format integer values | [Invalid changes](tests/test_document.py) · [Inline, paste, operator and bulk edits](tests/test_gui.py) |
| Missing or mismatched differences | Compare all word indices and reject unequal imports before mutation | [History and imports](tests/test_document.py) · [Views and cancellation](tests/test_gui.py) |
| Canceled Open discards edits | Stage decoding and confirm discard before replacing state | [Cancellation and malformed files](tests/test_gui.py) |
| Temporary and destination writes | Find and Update use memory. Save checks the final path and atomically replaces it | [Partial write, sync and replacement failures](tests/test_document.py) · [Sentinel and overwrite checks](tests/test_gui.py) |
| Zero columns | Validate the proposed grid before applying it | [Invalid layout](tests/test_document.py) |
| Navigation beyond the document | Bound plot offsets and map selections by absolute word index | [Views and short-file navigation](tests/test_gui.py) |

The [Linux workflow](.github/workflows/linux.yml) adds pinned dependencies, tests and a [desktop launch check](scripts/smoke_launcher.py). See [README.md](README.md) for artifact verification. Large-file performance and ECU-specific validation remain outside these checks.
