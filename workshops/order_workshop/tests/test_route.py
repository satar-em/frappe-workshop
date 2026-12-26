import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
import unittest

from check_route import request


class RouteTests(unittest.TestCase):
    def setUp(self):
        class Handler(BaseHTTPRequestHandler):
            def reply(self, status, payload):
                raw = json.dumps(payload).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)

            def do_GET(self):
                self.server.requests.append(("GET", self.path, self.headers.get("Authorization"), None))
                self.reply(404 if self.path.endswith("/missing") else 200, {"data": [{"id": "demo-model"}]})

            def do_POST(self):
                raw = self.rfile.read(int(self.headers.get("Content-Length", "0")))
                self.server.requests.append(("POST", self.path, self.headers.get("Authorization"), raw))
                self.reply(200, {"ok": True})

            def log_message(self, *_args):
                pass

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.requests = []
        self.thread = Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f"http://127.0.0.1:{self.server.server_port}/v1"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)

    def test_local_get_sends_bearer_token(self):
        result = request(self.base, "synthetic-token", "/models")
        self.assertEqual(result["data"][0]["id"], "demo-model")
        self.assertEqual(self.server.requests[-1][:3], ("GET", "/v1/models", "Bearer synthetic-token"))

    def test_local_post_serializes_body(self):
        payload = {"model": "demo-model", "stream": False}
        result = request(self.base, "synthetic-token", "/chat/completions", payload)
        method, path, auth, raw = self.server.requests[-1]
        self.assertEqual(result, {"ok": True})
        self.assertEqual((method, path, auth), ("POST", "/v1/chat/completions", "Bearer synthetic-token"))
        self.assertEqual(json.loads(raw), payload)

    def test_remote_http_and_unsafe_urls_are_rejected_before_connect(self):
        for base in (
            "http://example.com/v1",
            "http://user:pass@127.0.0.1/v1",
            "http://127.0.0.1/v1?token=x",
            "http://127.0.0.1/v2",
            "file:///tmp/v1",
        ):
            with self.subTest(base=base), self.assertRaises(SystemExit):
                request(base, "synthetic-token", "/models")

    def test_non_200_response_is_rejected(self):
        with self.assertRaisesRegex(SystemExit, "Gateway HTTP 404"):
            request(self.base, "synthetic-token", "/missing")


if __name__ == "__main__":
    unittest.main()
