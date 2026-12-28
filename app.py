"""Local desktop dashboard. Launch with python app.py."""
import json
import secrets
import threading
import webbrowser
from dataclasses import asdict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from check import PRESETS, ROOT, run, save_report

WEB = ROOT / "web"


class Dashboard(ThreadingHTTPServer):
    def __init__(self):
        super().__init__(("127.0.0.1", 0), Handler)
        self.host = f"127.0.0.1:{self.server_port}"
        self.origin = "http://" + self.host
        self.prefix = "/" + secrets.token_urlsafe(24) + "/"
        self.url = self.origin + self.prefix
        self.lock = threading.Lock()
        self.reports = {}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def headers_for(self, mime):
        self.send_response(200)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; script-src 'self' 'unsafe-inline'; "
                         "style-src 'self' 'unsafe-inline'; connect-src 'self'; "
                         "form-action 'none'; base-uri 'none'; frame-ancestors 'none'")
        self.end_headers()

    def do_GET(self):
        if self.headers.get("Host") != self.server.host:
            return self.send_error(403)
        if self.path.partition("?")[0] == "/practice":
            path, mime = WEB / "practice.html", "text/html"
        elif self.path.startswith(self.server.prefix):
            item = self.path[len(self.server.prefix):]
            if item in self.server.reports:
                path, mime = self.server.reports[item], "text/html"
            elif item in ("", "style.css", "ui.js"):
                path = WEB / (item or "index.html")
                mime = {"": "text/html", "style.css": "text/css", "ui.js": "text/javascript"}[item]
            else:
                return self.send_error(404)
        else:
            return self.send_error(404)
        try:
            data = path.read_bytes()
        except OSError:
            return self.send_error(404)
        self.headers_for(mime)
        self.wfile.write(data)

    def do_POST(self):
        if (self.headers.get("Host") != self.server.host or
                self.headers.get("Origin") != self.server.origin or
                self.path != self.server.prefix + "run" or
                self.headers.get_content_type() != "application/json"):
            return self.send_error(403)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 16384:
                raise ValueError
            self.connection.settimeout(10)
            req = json.loads(self.rfile.read(size))
            if (not isinstance(req, dict) or
                    req.get("profile") not in ("custom", *PRESETS) or
                    req.get("expected") not in ("Accepted", "Rejected") or
                    not all(isinstance(req.get(k), str) for k in
                            ("url", "username", "password", "userField", "passwordField",
                             "button", "success", "error")) or
                    (req["profile"] == "custom" and req.get("authorized") is not True)):
                raise ValueError
        except (ValueError, OSError, RecursionError):
            return self.send_error(400)
        if not self.server.lock.acquire(blocking=False):
            return self.send_error(409)
        try:
            self.headers_for("application/x-ndjson")

            def emit(**data):
                self.wfile.write(json.dumps(data).encode() + b"\n")

            result = run(req, self.server.origin + "/practice", lambda step: emit(step=step))
            req.clear()
            try:
                path = save_report(result)
                self.server.reports[path.name] = path
                link = path.name
            except OSError:
                link = None
            emit(result=asdict(result), report=link)
        except (ConnectionError, TimeoutError):
            pass
        finally:
            self.server.lock.release()


if __name__ == "__main__":
    with Dashboard() as server:
        print(f"Open {server.url}\nStop with Ctrl+C.", flush=True)
        webbrowser.open(server.url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
