#!/usr/bin/env python3
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
WEB_DIR = ROOT / "web"
sys.path.insert(0, str(ROOT / "src"))

from app import lambda_handler  # noqa: E402


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(WEB_DIR), **kwargs)

    def do_OPTIONS(self):
        if self.path == "/split":
            self._write_lambda_response(lambda_handler({"requestContext": {"http": {"method": "OPTIONS"}}}, None))
            return
        self.send_error(404)

    def do_POST(self):
        if self.path != "/split":
            self.send_error(404)
            return

        length = int(self.headers.get("Content-Length", "0"))
        body = self.rfile.read(length).decode("utf-8")
        result = lambda_handler(
            {
                "requestContext": {"http": {"method": "POST"}},
                "body": body,
            },
            None,
        )
        self._write_lambda_response(result)

    def do_GET(self):
        if self.path == "/config.js":
            payload = b'window.BILL_SPLIT_API_BASE_URL = "";\n'
            # Local page posts to the same origin.
            payload = b'window.BILL_SPLIT_API_BASE_URL = window.location.origin;\n'
            self.send_response(200)
            self.send_header("Content-Type", "application/javascript")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return
        super().do_GET()

    def _write_lambda_response(self, result):
        body = result.get("body", "")
        encoded = body.encode("utf-8")
        self.send_response(result["statusCode"])
        for key, value in result.get("headers", {}).items():
            self.send_header(key, value)
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        if encoded:
            self.wfile.write(encoded)

    def log_message(self, format, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), format % args))


def main():
    port = 8000
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"Local bill split calculator: http://127.0.0.1:{port}")
    print("Press Ctrl+C to stop.")
    server.serve_forever()


if __name__ == "__main__":
    main()
