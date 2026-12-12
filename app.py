import json
import os
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from engine import run


class Handler(BaseHTTPRequestHandler):
    def respond(self, status, body, mime="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path == "/":
            self.respond(200, Path("index.html").read_bytes(), "text/html")
        elif self.path == "/example.json":
            self.respond(200, Path("example.json").read_bytes())
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/run" or self.headers.get_content_type() != "application/json":
            return self.send_error(400)
        try:
            length = int(self.headers.get("Content-Length", 0))
            if not 0 < length <= 65536:
                raise ValueError("Use a JSON document of at most 64 KB")
            data = json.loads(self.rfile.read(length))
            output = json.dumps(run(data), allow_nan=False)
        except Exception as error:
            return self.respond(422, json.dumps({"error": str(error) or "Invalid input"}).encode())
        self.respond(200, output.encode())


if __name__ == "__main__":
    print("Open http://127.0.0.1:8000")
    HTTPServer((os.getenv("HOST", "127.0.0.1"), 8000), Handler).serve_forever()
