"""Lab 5: a small MCP-style client that starts the server over stdio."""

from __future__ import annotations

import json
import queue
import subprocess
import threading

from .mcp_server import META, PROTOCOL

CLIENT_INFO = {"name": "lab-client", "version": "1.0.0"}


class McpError(RuntimeError):
    def __init__(self, error: dict) -> None:
        super().__init__(f"{error['code']}: {error['message']}")
        self.code, self.data = error["code"], error.get("data")


# [region client]
class StdioClient:
    def __init__(self, command: list[str], env: dict,
                 timeout_s: float = 5.0) -> None:
        self.proc = subprocess.Popen(
            command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, text=True, env=env, bufsize=1)
        self.timeout_s, self.next_id = timeout_s, 0
        self.lines: queue.Queue[str] = queue.Queue()
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self) -> None:
        for line in self.proc.stdout:
            self.lines.put(line)

    def request(self, method: str, params: dict | None = None,
                version: str = PROTOCOL) -> dict:
        self.next_id += 1
        params = dict(params or {})
        params["_meta"] = {META + "protocolVersion": version,
                           META + "clientInfo": CLIENT_INFO,
                           META + "clientCapabilities": {}}
        msg = {"jsonrpc": "2.0", "id": self.next_id, "method": method,
               "params": params}
        self.proc.stdin.write(json.dumps(msg) + "\n")
        self.proc.stdin.flush()
        try:
            reply = json.loads(self.lines.get(timeout=self.timeout_s))
        except queue.Empty:
            raise TimeoutError(f"no reply to {method}") from None
        if reply.get("id") != self.next_id:
            raise RuntimeError("reply id does not match the request id")
        if "error" in reply:
            raise McpError(reply["error"])
        return reply["result"]

    def discover(self) -> dict:
        return self.request("server/discover")

    def list_tools(self) -> list[dict]:
        return self.request("tools/list")["tools"]

    def call_tool(self, name: str, arguments: dict) -> dict:
        return self.request("tools/call", {"name": name,
                                           "arguments": arguments})

    def close(self) -> int:
        self.proc.stdin.close()              # the polite way to stop
        try:
            return self.proc.wait(timeout=3)
        except subprocess.TimeoutExpired:
            self.proc.kill()
            return self.proc.wait()
# [end client]
