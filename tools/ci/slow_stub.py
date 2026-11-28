"""A metrics endpoint in CI that answers late.

  python3 tools/ci/slow_stub.py PORT FILE

A GET answers one metric after the number of seconds in FILE, at once while FILE is missing. A number
under the scrape's time stands in for a celestia-appd metrics page that takes long, one above it for
a port that does not answer: Prometheus reports both as "context deadline exceeded".
"""

import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

FILE = sys.argv[2]
BODY = b"ci_node 1\n"


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            with open(FILE, encoding="ascii") as f:
                time.sleep(float(f.read()))
        except (OSError, ValueError):
            pass
        try:
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; version=0.0.4")
            self.send_header("Content-Length", str(len(BODY)))
            self.end_headers()
            self.wfile.write(BODY)
        except OSError:
            pass  # Prometheus gave up on the scrape and closed the connection.

    def log_message(self, format, *args):
        pass


ThreadingHTTPServer.daemon_threads = True
ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), Handler).serve_forever()
