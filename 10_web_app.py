"""Put the agent on a web page:  python 10_web_app.py, then open http://localhost:8000"""
import importlib
import json
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from gemini import GeminiError, run

agent = importlib.import_module("8_agent").agent
PAGE = (Path(__file__).parent / "web" / "index.html").read_bytes()
PER_MINUTE = 10  # Each question costs money, so everyone shares a limit.
recent = []


def allowed(now):
    recent[:] = [moment for moment in recent if now - moment < 60]
    if len(recent) >= PER_MINUTE:
        return False
    recent.append(now)
    return True


def respond(raw):
    """Takes the request body. Returns a status and an answer."""
    try:
        goal = json.loads(raw)["goal"]
    except (ValueError, KeyError, TypeError):
        return 400, {"error": "Send a goal"}
    if not isinstance(goal, str) or not 3 <= len(goal.strip()) <= 300:
        return 400, {"error": "Write between 3 and 300 letters"}
    if not allowed(time.monotonic()):
        return 429, {"error": "Too many questions. Try again in a minute."}
    steps = []
    try:
        text, _ = agent(goal, lambda *_: False, steps.append)  # Visitors never get to save files.
    except GeminiError as problem:
        print(problem)  # Details stay on the server.
        return 502, {"error": "The model didn't answer. Try again."}
    return 200, {"text": text, "steps": [step.strip() for step in steps]}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send(200, "text/html; charset=utf-8", PAGE) if self.path == "/" else self.send(404, "text/plain", b"Not found")

    def do_POST(self):
        size = int(self.headers.get("Content-Length") or 0)
        if self.path != "/plan" or size > 5000:
            return self.send(404 if self.path != "/plan" else 413, "text/plain", b"Not accepted")
        status, answer = respond(self.rfile.read(size))
        self.send(status, "application/json", json.dumps(answer).encode())

    def send(self, status, kind, data):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def main():
    host, port = os.environ.get("HOST", "127.0.0.1"), int(os.environ.get("PORT", 8000))
    print(f"Open http://localhost:{port} (press Ctrl+C to stop)")
    ThreadingHTTPServer((host, port), Handler).serve_forever()


if __name__ == "__main__":
    run(main)
