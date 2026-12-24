"""Start the helpdesk MCP-style server on stdio.

    MCP_USER=amir MCP_ROLE=employee \
      python3 handbook/labs/31b-production-agents-mcp/mcp_stdio.py

Type one JSON-RPC message per line. Close input (Ctrl-D) to stop.
"""

import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from service.mcp_server import build_from_env, serve_stdio  # noqa: E402

if __name__ == "__main__":
    logging.basicConfig(stream=sys.stderr, level=logging.INFO)
    serve_stdio(build_from_env())
