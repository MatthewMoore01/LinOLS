#!/bin/bash
set -eu
# Standalone Python distributions can keep Tcl/Tk outside the system search path.
export LD_LIBRARY_PATH="$(python -c 'import sys; print(sys.base_prefix)')/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
python -m PyInstaller --clean --noconfirm --onefile --windowed --name LinOLS \
  --collect-data customtkinter --hidden-import PIL._tkinter_finder main.py
python scripts/manifest.py
