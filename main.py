"""Start LinOLS with native Apple Silicon Python."""

import platform
import sys


def main():
    if sys.platform != "darwin" or platform.machine() != "arm64":
        raise SystemExit("LinOLS requires native arm64 Python on an Apple Silicon Mac.")
    from tkinter import Tk
    from ui import LinOLS

    window = Tk(className="LinOLS")
    LinOLS(window)
    window.mainloop()


if __name__ == "__main__":
    main()
