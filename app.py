"""Local desktop dashboard. Launch with python app.py."""
import json
import secrets
import threading
import webbrowser
from contextlib import suppress
from dataclasses import asdict
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from time import monotonic

from logincheck.browsers import BROWSERS, REPORTS, ROOT
from logincheck.exports import FILES
from logincheck.reports import login_entry, overall, save_report
from logincheck.runner import run
from logincheck.sites import SITES, configuration

WEB = ROOT / "web"


def parse_run(req, practice_url):
    """Validate a single scenario before opening any browser."""
    if not isinstance(req, dict) or req.get("profile") not in tuple(SITES):
        raise ValueError
    if req.get("expected") not in ("Accepted", "Rejected"):
        raise ValueError
    if req["profile"] == "practice" and not all(
        isinstance(req.get(key), str) for key in ("username", "password")
    ):
        raise ValueError
    selected = req.get("browsers")
    if not isinstance(selected, list) or not 1 <= len(selected) <= len(BROWSERS):
        raise ValueError
    if any(name not in tuple(BROWSERS) for name in selected) or len(set(selected)) != len(selected):
        raise ValueError
    return selected, configuration(req, practice_url)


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
        self.send_header("Content-Type", mime + "; charset=utf-8" if mime.startswith("text/") else mime)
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
            if item == "catalog":
                self.headers_for("application/json")
                self.wfile.write(json.dumps(dict(sites=SITES, browsers=BROWSERS)).encode())
                return
            if item in self.server.reports:
                path = self.server.reports[item]
                mime = {
                    ".png": "image/png",
                    ".html": "text/html",
                    ".pdf": "application/pdf",
                    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                }[path.suffix]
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
            selected, cfg = parse_run(req, self.server.origin + "/practice")
        except (ValueError, OSError, RecursionError):
            return self.send_error(400)
        if not self.server.lock.acquire(blocking=False):
            return self.send_error(409)
        try:
            self.headers_for("application/x-ndjson")

            def emit(**data):
                self.wfile.write(json.dumps(data).encode() + b"\n")

            started = datetime.now(timezone.utc)
            start = monotonic()
            entries = []
            for name in selected:
                def progress(step, browser=name):
                    emit(browser=BROWSERS[browser], step=step)

                result = run(cfg, progress, browser=name, evidence_folder=REPORTS)
                if result.screenshot:
                    self.server.reports[result.screenshot] = REPORTS / result.screenshot
                entries.append(login_entry(result))
                emit(result=asdict(result))
            elapsed = monotonic() - start
            try:
                path = save_report(entries, started, elapsed, REPORTS)
                self.server.reports.update({n: REPORTS / n for n in FILES})
                link = path.name
            except OSError:
                link = None
            emit(status=overall(entries), report=link, seconds=elapsed)
        except (ConnectionError, TimeoutError):
            pass
        finally:
            self.server.lock.release()


if __name__ == "__main__":
    with Dashboard() as server:
        print(f"Open {server.url}\nStop with Ctrl+C.", flush=True)
        webbrowser.open(server.url)
        with suppress(KeyboardInterrupt):
            server.serve_forever()
