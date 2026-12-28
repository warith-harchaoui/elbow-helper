"""
What the CLI prints for a program to read: one JSON envelope, one error line.

Every JSON output is ``{"ok": true, "data": <result>, "error": null}``.
``ok`` says the command did its job, not that the answer is yes: a check
that answers "no" prints ``ok: true`` with that answer in ``data`` and
exits 1. A failure while JSON was asked for prints ``{"ok": false,
"data": null, "error": {"type": ..., "message": ...}}`` on stdout.

Whatever the mode, a failure that comes from outside the code (a file, the
network, a missing extra, the input) is one line on stderr and exit 1, never a
traceback. Any other exception is a bug of this package and goes through
whole, so that it gets reported. Ctrl-C exits 130, the shell convention.

The same contract holds across the AI Helpers suite (lot 7.4, 2026-12-28).

Author
------
Warith HARCHAOUI — https://linkedin.com/in/warith-harchaoui
"""

from __future__ import annotations

import json
import logging
import sys
from typing import ClassVar

import click

logger = logging.getLogger(__name__)

#: Failures that come from outside the code: one line on stderr, exit 1.
ANTICIPATED = (OSError, ValueError, ImportError, RuntimeError)

#: Exit code of an interrupted command: 128 + SIGINT.
INTERRUPTED = 130

_JSON_MODE = "envelope.json"


def emit(data: object) -> None:
    """Print *data* on stdout inside a successful envelope."""
    _write({"ok": True, "data": data, "error": None})


def _write(envelope: dict[str, object]) -> None:
    sys.stdout.write(json.dumps(envelope, ensure_ascii=False, indent=2) + "\n")


class Group(click.Group):
    """A command group that keeps the contract of this module.

    ``json_by_default`` names the sub-commands that print JSON with no option
    asked; the others switch to JSON with ``--json``.
    """

    json_by_default: frozenset[str] = frozenset()

    #: Exit code of an anticipated failure, per sub-command, when it is not 1:
    #: a yes/no check exits 0 for yes, 1 for no and 2 for a failure, as grep does.
    exit_codes_on_failure: ClassVar[dict[str, int]] = {}

    def wants_json(self, args: list[str]) -> bool:
        """Whether *args* ask for JSON; a sub-class narrows it for its own flags."""
        return "--json" in args or any(a in self.json_by_default for a in args)

    def parse_args(self, ctx: click.Context, args: list[str]) -> list[str]:
        # The sub-command's own context does not exist yet when a failure has
        # to be written, so the mode is read from the raw arguments here.
        ctx.meta[_JSON_MODE] = self.wants_json(args)
        return super().parse_args(ctx, args)

    def invoke(self, ctx: click.Context) -> object:
        try:
            return super().invoke(ctx)
        # click's own Exit and Abort are RuntimeErrors: they pass untouched.
        except (click.exceptions.Exit, click.Abort):
            raise
        except click.ClickException as exc:
            _fail(ctx, type(exc).__name__, exc.format_message())
            raise
        except KeyboardInterrupt:
            _fail(ctx, "KeyboardInterrupt", "interrupted")
            click.echo("interrupted", err=True)
            raise click.exceptions.Exit(INTERRUPTED) from None
        except ANTICIPATED as exc:
            logger.debug("command failed", exc_info=True)
            _fail(ctx, type(exc).__name__, str(exc))
            failure = click.ClickException(f"{type(exc).__name__}: {exc}")
            failure.exit_code = self.exit_codes_on_failure.get(
                ctx.invoked_subcommand or "", 1
            )
            raise failure from exc


def _fail(ctx: click.Context, kind: str, message: str) -> None:
    """Write the failed envelope, when JSON was asked for."""
    if ctx.meta.get(_JSON_MODE):
        _write({"ok": False, "data": None, "error": {"type": kind, "message": message}})
