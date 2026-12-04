# Git server for the course labs (the Git server is inside the codespace, so the labs need no GitHub repository).
# Why it exists: Nautobot syncs Jobs from a Git repository, and a learner pushes to it from the codespace terminal.
# It runs "git http-backend" (the smart HTTP protocol that ships with Git) for each request. Push is allowed:
# every repository has http.receivepack set to true. There is no login: the server is reachable only inside the
# codespace (Nautobot: http://git.lab:8000/<name>.git, the terminal: http://localhost:8002/<name>.git).
import os
import subprocess  # noqa: S404 - runs the fixed git http-backend command, with no shell
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = "/srv/git"


class Handler(BaseHTTPRequestHandler):
    def read_body(self):
        """The request body. A large git push comes in chunks (Transfer-Encoding: chunked) with no Content-Length."""
        if "chunked" not in self.headers.get("Transfer-Encoding", "").lower():
            length = int(self.headers.get("Content-Length") or 0)
            return self.rfile.read(length) if length else b""
        parts = []
        while True:
            size = int(self.rfile.readline().split(b";")[0].strip() or b"0", 16)
            if size == 0:
                self.rfile.readline()  # the empty line after the last chunk
                return b"".join(parts)
            parts.append(self.rfile.read(size))
            self.rfile.readline()  # the line end after each chunk

    def handle_git(self):
        path, _, query = self.path.partition("?")
        body = self.read_body()
        length = len(body)
        env = {
            "PATH": os.environ["PATH"], "GIT_PROJECT_ROOT": ROOT, "GIT_HTTP_EXPORT_ALL": "1",
            "REQUEST_METHOD": self.command, "PATH_INFO": path, "QUERY_STRING": query,
            "CONTENT_TYPE": self.headers.get("Content-Type", ""), "CONTENT_LENGTH": str(length),
            "REMOTE_ADDR": self.client_address[0], "REMOTE_USER": "lab",
            "HTTP_GIT_PROTOCOL": self.headers.get("Git-Protocol", ""),
        }
        if self.headers.get("Content-Encoding"):
            env["HTTP_CONTENT_ENCODING"] = self.headers["Content-Encoding"]
        run = subprocess.run(["git", "http-backend"], input=body, env=env, capture_output=True, check=False)  # noqa: S603, S607
        if run.returncode != 0:
            error = run.stderr or b"git http-backend failed with no message"
            print(f"500 {self.command} {path}: {error.decode(errors='replace').strip()}", flush=True)
            self.send_response(500)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(error)))
            self.end_headers()
            self.wfile.write(error)
            return
        out = run.stdout
        head, _, payload = out.partition(b"\r\n\r\n")
        if not _:
            head, _, payload = out.partition(b"\n\n")
        status, headers = 200, []
        for line in head.decode(errors="replace").splitlines():
            key, _, value = line.partition(":")
            if key.lower() == "status":
                status = int(value.strip().split()[0])
            elif key:
                headers.append((key, value.strip()))
        self.send_response(status)
        for key, value in headers:
            self.send_header(key, value)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)
        print(f"{status} {self.command} {path}", flush=True)

    do_GET = do_POST = handle_git

    def log_message(self, *args):
        pass


ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
