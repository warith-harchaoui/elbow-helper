"""Run the README / LISEZMOI quick start, as a newcomer pasting it would.

The DX review of 2026-12-21 found the second block calling
``robust_elbow(k_values, inertia)`` on two names it never defined. This test
executes every Python block of the section, in order, in one namespace.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parent.parent
_SECTIONS = {"README.md": "## Quick start", "LISEZMOI.md": "## Prise en main rapide"}


@pytest.mark.parametrize("name", sorted(_SECTIONS))
def test_quickstart_runs_as_written(name: str) -> None:
    text = (_ROOT / name).read_text(encoding="utf-8")
    start = text.index(_SECTIONS[name])
    section = text[start : text.index("\n## ", start + 1)]
    blocks = re.findall(r"```python\n(.*?)```", section, flags=re.S)
    assert len(blocks) >= 2, f"{name}: quick start blocks not found"
    namespace: dict[str, object] = {"__name__": "quickstart"}
    for code in blocks:
        exec(compile(code, name, "exec"), namespace)
    assert namespace["result"].knee_x == 6.0  # type: ignore[attr-defined]
