#!/usr/bin/env python3
"""Launch the canonical Taiwan Construction Bench (TCB) `TCBDatedWorld` HTTP/JSON-RPC MCP server."""
import sys

sys.path.insert(0, "/opt/world/lib")  # readable by root only; the grader and the rate tables are not in the image
try:
    from tcb_world import main
except ModuleNotFoundError:  # outside the image: the installed package
    from tcb_core.world.tcb_world import main

if __name__ == "__main__":
    raise SystemExit(main())
