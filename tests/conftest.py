import http.server
import threading

import pytest


class _Handler(http.server.BaseHTTPRequestHandler):
    # path -> list of (status, body) served in order; the last one repeats.
    routes = {}
    hits = {}

    def do_GET(self):
        seq = self.routes.get(self.path, [(404, "not found")])
        n = self.hits.get(self.path, 0)
        self.hits[self.path] = n + 1
        status, body = seq[min(n, len(seq) - 1)]
        data = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


@pytest.fixture
def http_server():
    _Handler.routes = {}
    _Handler.hits = {}
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    srv.base_url = f"http://127.0.0.1:{srv.server_address[1]}"
    srv.routes = _Handler.routes
    srv.hits = _Handler.hits
    yield srv
    srv.shutdown()
    srv.server_close()
