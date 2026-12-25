"""Runs all ten projects. Needs no key: a small stand-in plays the part of Gemini."""
import importlib
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from datetime import date, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest import mock

HERE = Path(__file__).parent
os.environ.pop("GEMINI_API_KEY", None)
sys.path.insert(0, str(HERE))
load = importlib.import_module
DRY, WET = ({"city": "Delhi", "rain_chance": chance, "high": 24} for chance in (10, 80))


class StandIn(BaseHTTPRequestHandler):
    seen = []

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.seen.append((self.path, dict(self.headers), body))
        bad = self.headers["x-goog-api-key"] == "wrong"
        reply = [{"error": {"message": "API key not valid."}}] if bad else {"steps": [{"type": "thought", "signature": "x"}, {"type": "model_output", "content": [{"type": "text", "text": "Hello"}]}]}
        data = json.dumps(reply).encode()
        self.send_response(400 if bad else 200)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *_):
        pass


class Projects(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(folder.name)

    def script(self, name, *more, **env):
        return subprocess.run([sys.executable, str(HERE / name), *more], capture_output=True, text=True, encoding="utf-8", stdin=subprocess.DEVNULL,
                              env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1", **env}, timeout=60)

    def test_1_to_7_run_without_a_key(self):
        for name in ["1_explain.py", "2_calendar.py", "3_study_buddy.py", "4_receipt.py", "6_search.py", "7_ask_notes.py"]:
            with self.subTest(name):
                result = self.script(name)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertTrue(result.stdout.strip())
                self.assertIn("Practice mode", result.stderr)

    def test_real_requests_and_errors(self):
        server = ThreadingHTTPServer(("127.0.0.1", 0), StandIn)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        url = f"http://127.0.0.1:{server.server_port}"
        self.assertIn("Hello", self.script("1_explain.py", GEMINI_API_KEY="test", GEMINI_URL=url).stdout)
        path, headers, body = StandIn.seen[-1]
        self.assertEqual((path, body["model"], body["store"]), ("/interactions", "gemini-helium", False))
        self.assertIn("API key not valid", self.script("1_explain.py", GEMINI_API_KEY="wrong", GEMINI_URL=url).stderr)

    def test_2_calendar(self):
        calendar = load("2_calendar")
        event = calendar.read_event("", date(2026, 12, 25))
        self.assertEqual(event["start"], "2026-12-31T16:00")
        text = calendar.calendar_file({**event, "title": "Plan; then lunch"}, datetime(2026, 12, 25))
        self.assertIn("DTEND:20261231T170000\r\n", text)
        self.assertIn("SUMMARY:Plan\\; then lunch", text)

    def test_3_tutor_sends_the_whole_talk(self):
        tutor = load("3_study_buddy").Tutor("rain")
        tutor.reply("Start"), tutor.reply("The sun")
        self.assertEqual([step["type"] for step in tutor.history], ["user_input", "model_output"] * 2)

    def test_4_receipt_adds_up(self):
        check = load("4_receipt").check
        self.assertTrue(check({"items": [{"price": "0.10"}, {"price": "0.20"}], "total": "0.30"})[1])
        self.assertFalse(check({"items": [{"price": "5"}], "total": "6"})[1])

    def test_5_weather(self):
        weather = load("5_weather")
        for facts, words in [(WET, "Take an umbrella"), (DRY, "No umbrella"), ({"error": "down"}, "couldn't check")]:
            with mock.patch.object(weather, "get_weather", return_value=facts):
                self.assertIn(words, weather.answer("?"))

    def test_6_and_7_find_the_right_line(self):
        self.assertIn("Charge", load("6_search").search("charging the headset")[0][2])
        text, source = load("7_ask_notes").answer("When does the lab open?")
        self.assertIn("10 in the morning", text)
        self.assertEqual(source[0], "lab.md, line 2")
        self.assertEqual(load("7_ask_notes").answer("zebra quiz")[1], None)

    def test_8_agent(self):
        outing = load("8_agent")
        for facts, place in [(WET, "National Museum"), (DRY, "Lodhi Garden")]:
            with mock.patch.dict(outing.TOOLS, get_weather=lambda city: facts):
                text, used = outing.agent("Plan a day", lambda *_: True)
                self.assertIn(place, text)
                self.assertEqual(used, ["get_weather", "find_places", "save_plan"])
                self.assertIn(place, Path("plan.txt").read_text(encoding="utf-8"))
        with mock.patch.object(outing, "practice", return_value=outing.call("format_disk")):
            text, used = outing.agent("Plan", lambda *_: True)
            self.assertIn("too many steps", text)
            self.assertEqual(used, [])

    def test_9_and_10(self):
        outing = load("8_agent")
        app = load("10_web_app")
        with mock.patch.dict(outing.TOOLS, get_weather=lambda city: DRY):
            self.assertTrue(all(good == times for _, good, times in load("9_test_agent").score()))
            status, answer = app.respond(b'{"goal": "Plan a day"}')
            self.assertEqual(status, 200)
            self.assertIn("Lodhi", answer["text"])
            self.assertFalse(Path("plan.txt").exists())
            self.assertEqual([app.respond(bad)[0] for bad in (b"", b"[]", b'{"goal": 5}', b'{"goal": "x"}')], [400] * 4)
            self.assertEqual([app.respond(b'{"goal": "Plan a day"}')[0] for _ in range(10)][-1], 429)


if __name__ == "__main__":
    unittest.main()
