"""Mock device API for Lab 11 of Creating Nautobot Apps.

Why it exists: the SSoT lab needs an outside system to sync from, and every learner gets the same data
in their own codespace, with no real server. It serves devices.json on GET /api/devices/ and answers
GET /health. Python standard library only.
"""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

DATA = Path(__file__).with_name("devices.json")


class Handler(BaseHTTPRequestHandler):
    """Answer the two routes and log each request on one line."""

    def do_GET(self):  # noqa: N802 - name required by BaseHTTPRequestHandler
        path = self.path.split("?")[0].rstrip("/")
        if path == "/api/devices":
            self._send(200, DATA.read_bytes())
        elif path == "/health":
            self._send(200, b'{"status": "ok"}')
        else:
            self._send(404, b'{"detail": "Not found"}')

    def _send(self, code, body):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        print(f"{self.command} {self.path} {args[1] if len(args) > 1 else ''}", flush=True)


if __name__ == "__main__":
    json.loads(DATA.read_text())
    ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
