"""A tutor that remembers the conversation:  python 3_study_buddy.py "the water cycle" """
import sys

from gemini import ask, run, text_of

RULES = "You are a patient tutor. Ask one short question at a time about {topic}. Say if the last answer was right, and why. Never give the answer before the learner tries."
PRACTICE = ["What makes water rise from the sea into the air?",
            "Yes, heat from the sun turns it into vapour. What happens to that vapour high up, where it's cold?",
            "Right, it turns back into tiny drops and we see a cloud. What makes those drops fall?",
            "Exactly, they join until they're too heavy. That's the whole cycle. Well done!"]


class Tutor:
    def __init__(self, topic):
        self.rules, self.history, self.turn = RULES.format(topic=topic), [], 0

    def reply(self, message):
        self.history.append({"type": "user_input", "content": message})
        steps = ask(self.history, PRACTICE[min(self.turn, len(PRACTICE) - 1)], system_instruction=self.rules)
        self.history += steps  # The model forgets everything, so we send the whole talk each time.
        self.turn += 1
        return text_of(steps)


def main():
    tutor = Tutor(sys.argv[1] if len(sys.argv) > 1 else "the water cycle")
    print("Tutor:", tutor.reply("Start with your first question."))
    while True:
        try:
            answer = input("You (press Enter to stop): ").strip()
        except EOFError:
            answer = ""
        if not answer:
            break
        print("Tutor:", tutor.reply(answer))


if __name__ == "__main__":
    run(main)
