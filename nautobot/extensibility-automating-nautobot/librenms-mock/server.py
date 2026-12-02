# Mock LibreNMS API: serves the nautobot-app-ssot v4.8.0 test fixtures on the routes the LibreNMS integration reads.
import json, re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
F = "/fixtures/"
ROUTES = [(r"^/api/v0/devices/?$", "get_librenms_devices"), (r"^/api/v0/ports/?$", "get_librenms_ports"),
          (r"^/api/v0/port/\d+/?$", "get_librenms_port_detail"), (r"^/api/v0/resources/locations/?$", "get_librenms_locations")]
class H(BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.split("?")[0]
        for rx, name in ROUTES:
            if re.match(rx, path):
                body = open(F + name + ".json", "rb").read()
                print(f"200 {path} token={'yes' if self.headers.get('X-Auth-Token') else 'NO'}", flush=True)
                self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(body); return
        if re.match(r"^/api/v0/devices/[^/]+/ip/?$", path):
            body = b'{"status": "ok", "count": 0, "addresses": []}'
            print(f"200 {path} (empty ip list)", flush=True)
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(body); return
        print(f"404 {path}", flush=True)
        self.send_response(404); self.end_headers()
ThreadingHTTPServer(("0.0.0.0", 8000), H).serve_forever()
