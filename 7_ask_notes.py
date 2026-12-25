"""Answers from your own notes, with the line they came from:  python 7_ask_notes.py "When does the lab open?" """
import importlib
import json
import sys

from gemini import ask, as_json, run, text_of

search = importlib.import_module("6_search").search
SCHEMA = {"type": "object", "properties": {"answer": {"type": "string"}, "source": {"type": "integer", "description": "Number of the line used, or 0 if no line answers it"}},
          "required": ["answer", "source"]}


def answer(question):
    found = search(question, 4)
    listed = "\n".join(f"[{n}] {text}" for n, (_, _, text) in enumerate(found, 1))
    score, _, best = found[0]
    practice = json.dumps({"answer": best, "source": 1} if score > .3 else {"answer": "", "source": 0})
    reply = json.loads(text_of(ask(f"Answer only from these notes. If they don't say, use source 0.\n\n{listed}\n\nQuestion: {question}", practice, **as_json(SCHEMA))))
    if not 1 <= reply["source"] <= len(found):  # Never trust a source you haven't checked.
        return "Your notes don't say.", None
    return reply["answer"], found[reply["source"] - 1][1:]


def main():
    question = sys.argv[1] if len(sys.argv) > 1 else "When does the lab open?"
    text, source = answer(question)
    print(f"{question}\n{text}")
    if source:
        print(f'\nFrom {source[0]}: "{source[1]}"')


if __name__ == "__main__":
    run(main)
