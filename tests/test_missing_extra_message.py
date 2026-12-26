"""A console script without its extra prints one line, not a traceback.

The DX review of 2026-12-21 found that every ``*-mcp --help`` run on a base
install answered with a Python traceback, the useful ``pip install`` line at
its very end. Each case imports the module in a child process with the extra's
package blocked, once under the console script's name, once as a library.
"""

from __future__ import annotations

import subprocess
import sys

import pytest

_CASES = [
    ("elbow_helper.mcp_server", "elbow-helper-mcp", "fastmcp"),
]

_CHILD = """
import sys
sys.modules[{blocked!r}] = None  # what a base install looks like
sys.argv[0] = {argv0!r}
import {module}
"""


def _run(module: str, blocked: str, argv0: str) -> subprocess.CompletedProcess[str]:
    code = _CHILD.format(module=module, blocked=blocked, argv0=argv0)
    return subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, timeout=120
    )


@pytest.mark.parametrize(("module", "script", "blocked"), _CASES)
def test_console_script_says_one_line(module: str, script: str, blocked: str) -> None:
    proc = _run(module, blocked, f"/venv/bin/{script}")
    assert proc.returncode == 1
    assert "pip install" in proc.stderr
    assert "Traceback" not in proc.stderr


@pytest.mark.parametrize(("module", "script", "blocked"), _CASES)
def test_library_import_still_raises_importerror(
    module: str, script: str, blocked: str
) -> None:
    proc = _run(module, blocked, "some-app")
    assert proc.returncode == 1
    assert "ImportError" in proc.stderr
