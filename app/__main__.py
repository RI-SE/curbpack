"""Studio.

A packaged build is one file. A Check starts that file again with argv0 set to
the tool name. This entry runs that tool. The server starts only for Studio's
own name. A source checkout still reaches the programs in checks/bin.
"""

from __future__ import annotations

import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    raw = sys.argv if argv is None else argv
    from checks.schema import registered_commands

    if Path(raw[0]).name in registered_commands():
        from checks.__main__ import main as tool_main

        return tool_main(raw)
    from app.server import main as serve

    serve()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
