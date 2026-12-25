"""Explain anything to anyone:  python 1_explain.py "black holes" "a cricket fan" """
import sys

from gemini import ask, run, text_of

PRACTICE = "Think of the sky as a sponge. The sun lifts water from seas and rivers, the sponge fills up, and when it's too full, it drips. That drip is rain."


def explain(topic, reader):
    prompt = f"Explain {topic} to {reader}. Use at most 60 words and one comparison they already know."
    return text_of(ask(prompt, PRACTICE))


def main():
    topic, reader = (sys.argv[1:] + ["why it rains", "a ten-year-old"][len(sys.argv) - 1:])[:2]
    print(f"{topic}, for {reader}:\n\n{explain(topic, reader)}")


if __name__ == "__main__":
    run(main)
