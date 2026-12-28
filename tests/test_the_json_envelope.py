"""
Every JSON the CLI prints is one envelope, ``{ok, data, error}``.

The suite settled the contract on 2026-12-28 (see
:mod:`elbow_helper.envelope`). ``knee``, ``elbow`` and ``locator`` print JSON
with no option, so each prints the envelope with no option. An abstention is
an answer, not a failure: ``ok`` stays true, ``is_clear`` is false, and
``--strict`` still exits 3. ``diagnostics`` prints an SVG and stays as it is.
"""

from __future__ import annotations

import json

from click.testing import CliRunner

from elbow_helper.cli import cli


def test_an_abstention_is_an_answer() -> None:
    result = CliRunner().invoke(cli, ["knee", "--y-values", "1,2,3", "--strict"])
    assert result.exit_code == 3
    payload = json.loads(result.stdout)
    assert payload["ok"] is True
    assert payload["data"]["is_clear"] is False


def test_a_refused_input_is_a_failed_envelope() -> None:
    result = CliRunner().invoke(cli, ["knee", "--y-values", "1,2,x"])
    assert result.exit_code != 0
    payload = json.loads(result.stdout)
    assert payload["ok"] is False
    assert payload["data"] is None
    assert payload["error"]["type"]
