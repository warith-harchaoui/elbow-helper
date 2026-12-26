"""MCP server — the agent-tool door (optional ``[mcp]`` extra), via fastmcp.

The fourth of elbow-helper's surfaces lets an AI agent call the pipeline as
Model-Context-Protocol tools by mounting ``fastmcp`` on a copy of
:mod:`elbow_helper.api`'s FastAPI app: the four REST operations already
tagged with an explicit ``operation_id`` there (``knee``/``elbow``/
``diagnostics``/``locator``) become the four MCP tools here, automatically,
with the same request/response schema. Rename or extend a route in
``api.py`` and this door follows without a second edit: MCP must never be
a standalone, hand-written tool server that could drift from the REST API.

MCP is served over **Streamable HTTP** (mounted at ``/mcp`` on a running
app), not stdio: an HTTP-based MCP client pointed at the running server's
``/mcp`` endpoint is what ``fastmcp`` offers. The same four tools are
also just REST endpoints an agent (or a human with curl) can hit directly.

Run it with::

    pip install 'elbow-helper[mcp]'
    uvicorn elbow_helper.mcp_server:app --port 8021   # or: python -m elbow_helper.mcp_server

MCP endpoint: ``http://127.0.0.1:8021/mcp``. Runs on a different port from
:mod:`elbow_helper.api`'s 8020 by default so both doors can run side by side.

Consumes: ``fastmcp`` (optional, pulls in ``fastapi``/``mcp``),
:mod:`elbow_helper.api`.
Produces: :data:`app` (the ASGI application), :func:`build_server`.

Author
------
Warith Harchaoui, <warithmetics@deraison.ai>
"""

from __future__ import annotations

import os
import sys
from contextlib import asynccontextmanager
from typing import TYPE_CHECKING

try:
    from fastmcp import FastMCP
    from fastmcp.server.providers.openapi import MCPType
except ImportError as exc:  # pragma: no cover - exercised only without the extra
    _msg = "the MCP server needs the [mcp] extra. Run: pip install 'elbow-helper[mcp]'"
    # Run as the console script, a traceback would bury this one useful line;
    # a library import keeps the ImportError its callers catch.
    if os.path.basename(sys.argv[0]).startswith("elbow-helper-mcp"):
        raise SystemExit(_msg) from None
    raise ImportError(_msg) from exc

from .api import create_app

if TYPE_CHECKING:  # pragma: no cover - typing only
    from fastapi import FastAPI

# The only REST operations exposed as MCP tools — matches the operation_id
# set on each route in elbow_helper.api.create_app(). An explicit allowlist
# (rather than excluding FastAPI's auto /docs, /openapi.json) so a future
# route added to the API door doesn't silently become an MCP tool without a
# deliberate opt-in.
_EXPOSED_OPERATIONS = ["knee", "elbow", "diagnostics", "locator"]


def build_server(app: FastAPI) -> FastMCP:
    """Mount the MCP server (allowlisted operations) onto ``app``."""
    allowed = set(_EXPOSED_OPERATIONS)
    mcp = FastMCP.from_fastapi(
        app=app,
        name=app.title,
        route_map_fn=lambda route, _t: (
            MCPType.TOOL if route.operation_id in allowed else MCPType.EXCLUDE
        ),
    )
    mcp_app = mcp.http_app(path="/mcp", json_response=True)
    orig_lifespan = app.router.lifespan_context

    @asynccontextmanager
    async def _combined_lifespan(target_app):
        async with orig_lifespan(target_app):
            async with mcp_app.lifespan(target_app):
                yield

    app.router.lifespan_context = _combined_lifespan
    for route in mcp_app.routes:
        app.router.routes.append(route)
    return mcp


# A fresh app (not elbow_helper.api's module-level one) with the MCP server
# mounted at /mcp, so `uvicorn elbow_helper.mcp_server:app` works out of the box.
app = create_app()
build_server(app)


def main(argv: list[str] | None = None) -> None:
    """Run the MCP-mounted app over HTTP (the ``python -m elbow_helper.mcp_server`` path).

    Binds to ``127.0.0.1:8021`` by default (override with ``--host`` /
    ``--port``). A click command, so ``--help`` answers instead of starting
    the server.
    """
    import click

    @click.command(context_settings={"help_option_names": ["-h", "--help"]})
    @click.option("--host", default="127.0.0.1", show_default=True)
    @click.option("--port", default=8021, type=int, show_default=True)
    def serve(host: str, port: int) -> None:
        """Serve the elbow-helper API and its MCP endpoint (/mcp)."""
        import uvicorn

        uvicorn.run(app, host=host, port=port)

    serve.main(args=argv, prog_name="elbow-helper-mcp")


if __name__ == "__main__":  # pragma: no cover
    main()
