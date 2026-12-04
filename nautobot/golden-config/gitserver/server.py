"""Course Git server for the Golden Config lab: smart HTTP (clone and push), no authentication, inside the codespace only."""
import os, subprocess, shutil
from wsgiref.simple_server import make_server, WSGIRequestHandler
ROOT = "/repos"
def seed():
    os.makedirs(ROOT, exist_ok=True)
    for name in sorted(os.listdir("/seed")):
        bare = f"{ROOT}/{name}.git"
        if os.path.exists(bare):
            continue
        work = f"/tmp/{name}"
        shutil.copytree(f"/seed/{name}", work)
        run = lambda *a, cwd=work: subprocess.run(a, cwd=cwd, check=True, capture_output=True)
        run("git", "init", "-q", "-b", "main")
        run("git", "-c", "user.name=course", "-c", "user.email=course@lab", "add", "-A")
        run("git", "-c", "user.name=course", "-c", "user.email=course@lab", "commit", "-q", "--allow-empty", "-m", "seed")
        subprocess.run(["git", "clone", "-q", "--bare", work, bare], check=True)
        subprocess.run(["git", "-C", bare, "config", "http.receivepack", "true"], check=True)
        print("seeded", bare)
def app(environ, start):
    env = {k: v for k, v in environ.items() if isinstance(v, str)}
    env.update(GIT_PROJECT_ROOT=ROOT, GIT_HTTP_EXPORT_ALL="1", REMOTE_USER="course")
    length = int(environ.get("CONTENT_LENGTH") or 0)
    body = environ["wsgi.input"].read(length) if length else b""
    if environ.get("HTTP_TRANSFER_ENCODING") == "chunked" and not length:
        body = environ["wsgi.input"].read()
    p = subprocess.run(["git", "http-backend"], input=body, env=env, capture_output=True)
    head, _, out = p.stdout.partition(b"\r\n\r\n")
    status, headers = "200 OK", []
    for line in head.decode().split("\r\n"):
        if not line: continue
        k, v = line.split(":", 1)
        if k.lower() == "status": status = v.strip()
        else: headers.append((k, v.strip()))
    start(status, headers)
    return [out]
class Quiet(WSGIRequestHandler):
    def log_message(self, fmt, *a): print("git", self.command, self.path.split("?")[0])
if __name__ == "__main__":
    seed()
    make_server("0.0.0.0", 8000, app, handler_class=Quiet).serve_forever()
