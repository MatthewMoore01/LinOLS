"""Run on a fresh Xvfb display without a window manager."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

from Xlib import X, display, protocol, error


def windows():
    for window in connection.screen().root.query_tree().children:
        try:
            if (
                window.get_wm_name() == "LinOLS"
                and window.get_attributes().map_state == X.IsViewable
            ):
                yield window
        except error.BadWindow:
            continue


def wait_for(mapped):
    deadline = time.monotonic() + 45
    while time.monotonic() < deadline:
        window = next(windows(), None)
        if bool(window) == mapped:
            return window
        time.sleep(0.1)
    raise RuntimeError(f"Timed out waiting for LinOLS mapped={mapped}")


connection = display.Display()
assert not list(windows()), "Run with xvfb-run -a"
metadata = json.loads(Path("dist/LinOLS.json").read_text())
with open("dist/LinOLS", "rb") as binary:
    assert metadata["sha256"] == hashlib.file_digest(binary, "sha256").hexdigest()
assert (
    metadata["revision"]
    == subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
)
if os.environ.get("GITHUB_ACTIONS"):
    assert not metadata["dirty"]
with tempfile.TemporaryDirectory() as staging:
    prefix = Path(staging)
    executable = prefix / "bin/LinOLS"
    executable.parent.mkdir()
    shutil.copy2("dist/LinOLS", executable)
    share = prefix / "share"
    icon = share / "icons/hicolor/512x512/apps/linols.png"
    icon.parent.mkdir(parents=True)
    shutil.copy2("icon.png", icon)
    launcher = share / "applications/LinOLS.desktop"
    launcher.parent.mkdir()
    launcher.write_text(
        Path("LinOLS.desktop").read_text().replace("/usr/local", staging)
    )
    subprocess.run(["desktop-file-validate", launcher], check=True)
    subprocess.run(
        ["gio", "launch", launcher],
        check=True,
        cwd=prefix,
        env=dict(os.environ, XDG_DATA_HOME=str(share)),
    )
    window = wait_for(True)
    window.send_event(
        protocol.event.ClientMessage(
            window=window,
            client_type=connection.intern_atom("WM_PROTOCOLS"),
            data=(
                32,
                [connection.intern_atom("WM_DELETE_WINDOW"), X.CurrentTime, 0, 0, 0],
            ),
        )
    )
    connection.flush()
    wait_for(False)
    print("Verified executable checksum, revision, desktop launch and window close.")
