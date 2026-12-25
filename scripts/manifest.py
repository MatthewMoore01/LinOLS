"""Describe a local build honestly even outside CI."""

import hashlib
import json
import platform
import subprocess
import sys
from pathlib import Path


def run(*args):
    return subprocess.check_output(args, text=True).strip()


binary = Path("dist/LinOLS")
with binary.open("rb") as file:
    digest = hashlib.file_digest(file, "sha256").hexdigest()
metadata = {
    "revision": run("git", "rev-parse", "HEAD"),
    "dirty": bool(run("git", "status", "--porcelain")),
    "python": platform.python_version(),
    "platform": platform.platform(),
    "dependencies": run(sys.executable, "-m", "pip", "freeze", "--all").splitlines(),
    "sha256": digest,
}
binary.with_suffix(".json").write_text(json.dumps(metadata, indent=2) + "\n")
