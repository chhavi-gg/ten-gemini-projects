"""Talks to Gemini with Python's own library. Without a key, it uses the practice replies in each project."""
import json
import math
import os
import sys
import urllib.error
import urllib.request

BASE = os.environ.get("GEMINI_URL", "https://generativelanguage.googleapis.com/v1beta")
MODEL = os.environ.get("GEMINI_MODEL", "gemini-helium")
EMBEDDER = "gemini-embedding-2"
KEY = os.environ.get("GEMINI_API_KEY")

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")  # So ₹ and emoji also work when you save the output to a file on Windows.

if not KEY:
    print("Practice mode: these replies are examples. Set GEMINI_API_KEY to talk to the real model.\n", file=sys.stderr)


class GeminiError(Exception):
    pass


def post(path, body):
    request = urllib.request.Request(f"{BASE}/{path}", json.dumps(body).encode(), {
        "Content-Type": "application/json",
        "x-goog-api-key": KEY,  # In a header, so the key never ends up in a web address or a log.
        "Api-Revision": "2026-05-20",
    })
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        try:
            details = json.load(error)
            details = details[0] if isinstance(details, list) else details  # Some addresses wrap it in a list.
            reason = details["error"]["message"]
        except (ValueError, KeyError, IndexError, TypeError):
            reason = error.reason
        raise GeminiError(f"Gemini said no ({error.code}): {reason}") from None
    except OSError as error:
        raise GeminiError(f"Couldn't reach Gemini: {error}") from None


def say(text):
    """A practice reply, in the same shape as a real one."""
    return [{"type": "model_output", "content": [{"type": "text", "text": text}]}]


def call(name, /, **arguments):
    """A practice request to use a tool, in the same shape as a real one."""
    return [{"type": "function_call", "id": f"practice-{name}", "name": name, "arguments": arguments}]


def ask(input, practice, **more):
    """Send one request and return the steps the model took."""
    if not KEY:
        return practice if isinstance(practice, list) else say(practice)
    return post("interactions", {"model": MODEL, "store": False, "input": input, **more})["steps"]


def text_of(steps):
    return "".join(part["text"] for step in steps if step["type"] == "model_output"
                   for part in step["content"] if part["type"] == "text")


def as_json(schema):
    """Ask for data in a fixed shape instead of free text."""
    return {"response_format": {"type": "text", "mime_type": "application/json", "schema": schema}}


def numbers(text):
    """Turns text into a list of numbers. Similar meanings get similar numbers."""
    if not KEY:  # Practice: count groups of three letters. It matches spelling, not meaning.
        counts, clean = [0.0] * 997, f" {text.lower()} "
        for i in range(len(clean) - 2):
            counts[sum(ord(c) * 31 ** n for n, c in enumerate(clean[i:i + 3])) % 997] += 1
        return counts
    body = {"model": f"models/{EMBEDDER}", "content": {"parts": [{"text": text}]}}
    return post(f"models/{EMBEDDER}:embedContent", body)["embedding"]["values"]


def likeness(a, b):
    return sum(x * y for x, y in zip(a, b)) / ((math.hypot(*a) * math.hypot(*b)) or 1)


def run(main):
    """Start a project and turn problems into one clear line."""
    try:
        main()
    except GeminiError as problem:
        sys.exit(str(problem))
    except KeyboardInterrupt:
        print()
