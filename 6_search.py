"""Search by meaning:  python 6_search.py "my headset won't turn on" """
import json
import sys
from pathlib import Path

from gemini import EMBEDDER, KEY, likeness, numbers, run

NOTES = Path(__file__).parent / "notes"
SAVED = Path("numbers.json")


def lines():
    return [(f"{path.name}, line {n}", line.strip()) for path in sorted(NOTES.glob("*.md"))
            for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1) if line.strip() and not line.startswith("#")]


def library():
    """Turn each line into numbers once, and keep them. Asking again would cost time and money."""
    saved = json.loads(SAVED.read_text()) if SAVED.exists() else {}
    source, found = EMBEDDER if KEY else "practice", []
    for place, text in lines():
        name = f"{source}|{text}"
        if name not in saved:
            saved[name] = numbers(f"title: none | text: {text}" if KEY else text)
        found.append((place, text, saved[name]))
    SAVED.write_text(json.dumps(saved))
    return found


def search(question, count=3):
    target = numbers(f"task: search result | query: {question}" if KEY else question)
    return sorted(((likeness(target, values), place, text) for place, text, values in library()), reverse=True)[:count]


def main():
    question = sys.argv[1] if len(sys.argv) > 1 else "charging the headset"
    print(f"Closest to: {question}\n")
    for score, place, text in search(question):
        print(f"{score:.2f}  {text}\n      {place}")


if __name__ == "__main__":
    run(main)
