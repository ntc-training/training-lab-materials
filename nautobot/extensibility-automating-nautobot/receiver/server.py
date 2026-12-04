# Webhook receiver for the webhook lab (webhooks stay inside the codespace).
# Why it exists: a learner sees the full message that Nautobot sends (headers and body), and whether its signature
# is valid, with no Slack account and no public site.
# POST any path: keeps the message and prints it to the log. GET /: a page with the last 20 messages, newest first.
# The signature check uses WEBHOOK_SECRET from .env: the HMAC-SHA512 of the body, in hex.
import hashlib, hmac, html, json, os, time
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SECRET = os.environ.get("WEBHOOK_SECRET", "").encode()
MESSAGES = deque(maxlen=20)


def check_signature(headers, body):
    """Returns (header name, result). Nautobot sends the signature only when the webhook has a secret."""
    for name, value in headers.items():
        if "signature" in name.lower():
            if not SECRET:
                return name, "not checked: WEBHOOK_SECRET is empty"
            expected = hmac.new(SECRET, body, hashlib.sha512).hexdigest()
            return name, "valid" if hmac.compare_digest(expected, value.strip()) else "NOT valid"
    return None, "no signature header (the webhook has no secret)"


class Handler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        header, result = check_signature(self.headers, body)
        try:
            data = json.loads(body)
            text = json.dumps(data, indent=2)
            if isinstance(data, dict):
                event = f"{data.get('event', '?')} {data.get('model', '?')} by {data.get('username', '?')}"
            else:  # a custom body template can send a JSON list or a single value
                event = f"JSON {type(data).__name__}, not an object"
        except ValueError:
            text, event = body.decode(errors="replace"), "not JSON"
        msg = {"time": time.strftime("%H:%M:%S"), "path": self.path, "event": event, "headers": dict(self.headers),
               "signature": f"{header}: {result}" if header else result, "body": text}
        MESSAGES.appendleft(msg)
        print(f"--- {msg['time']} POST {self.path} | {event} | signature {msg['signature']}", flush=True)
        for k, v in msg["headers"].items():
            print(f"{k}: {v}", flush=True)
        print(text, flush=True)
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", "9")
        self.end_headers()
        self.wfile.write(b"received\n")

    def do_GET(self):
        rows = "".join(
            f"<section><h2>{html.escape(m['time'])} &middot; {html.escape(m['event'])}</h2>"
            f"<p class=sig>Signature: {html.escape(m['signature'])}</p>"
            f"<h3>Headers</h3><pre>{html.escape(chr(10).join(f'{k}: {v}' for k, v in m['headers'].items()))}</pre>"
            f"<h3>Body</h3><pre>{html.escape(m['body'])}</pre></section>" for m in MESSAGES
        ) or "<p>No messages yet. Change an object in Nautobot that a webhook watches, then refresh this page.</p>"
        page = ("<!doctype html><meta charset=utf-8><title>Webhook receiver</title><style>"
                "body{font:15px/1.45 system-ui,sans-serif;margin:24px;max-width:1100px}"
                "section{border:1px solid #ccc;border-radius:6px;padding:4px 16px;margin:12px 0}"
                "h2{font-size:17px}h3{font-size:14px;margin:10px 0 4px}.sig{font-weight:600}"
                "pre{background:#f4f4f4;padding:8px;overflow:auto;font-size:13px}</style>"
                f"<h1>Webhook receiver</h1><p>Address for Nautobot: <code>http://receiver.lab:8000/</code>. "
                f"Last {MESSAGES.maxlen} messages, newest first.</p>{rows}")
        body = page.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        # A port forward (gh codespace ports forward) does not pass the connection close on, so the length ends the page.
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):  # the POST handler prints its own lines
        pass


print("Webhook receiver on port 8000. Signature check:", "on" if SECRET else "off (WEBHOOK_SECRET is empty)", flush=True)
ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
