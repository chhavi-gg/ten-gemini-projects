"""An agent that plans an outing, and asks before it saves:  python 8_agent.py "Plan a cheap Saturday in Delhi" """
import importlib
import json
import sys
from pathlib import Path

from gemini import ask, call, run, text_of

get_weather = importlib.import_module("5_weather").get_weather
PLACES = json.loads((Path(__file__).parent / "notes" / "places.json").read_text(encoding="utf-8"))
RULES = "You plan outings. Check the places and the weather before you suggest anything. Suggest only places from find_places. Then save the plan."
LIMIT = 6


def find_places(indoors):
    return [place for place in PLACES if place["indoors"] == indoors]


def save_plan(text):
    Path("plan.txt").write_text(text, encoding="utf-8")
    return "Saved plan.txt"


def tool(name, description, **properties):
    return {"type": "function", "name": name, "description": description,
            "parameters": {"type": "object", "properties": properties, "required": list(properties)}}


TOOLS = {"get_weather": get_weather, "find_places": find_places, "save_plan": save_plan}
ASK_FIRST = {"save_plan"}  # Anything that changes something needs a yes.
DESCRIPTIONS = [
    tool("get_weather", "Tomorrow's weather for a city.", city={"type": "string"}),
    tool("find_places", "Places to visit in Delhi.", indoors={"type": "boolean"}),
    tool("save_plan", "Save the finished plan to a file.", text={"type": "string"}),
]


def practice(history):
    """Follows the steps a model would take, using the real tool results."""
    if "plan" not in history[0]["content"].lower():
        return "I only plan outings, so I can't do that."
    results = [json.loads(step["result"][0]["text"]) for step in history if step["type"] == "function_result"]
    if not results:
        return call("get_weather", city="Delhi")
    rainy = results[0].get("rain_chance", 100) >= 50
    if len(results) == 1:
        return call("find_places", indoors=rainy)
    first, second = results[1][:2]
    plan = f"Start at {first['name']} (₹{first['price']}), then {second['name']} (₹{second['price']}). {'It may rain, so both are indoors.' if rainy else 'It should stay dry, so both are outdoors.'}"
    return call("save_plan", text=plan) if len(results) == 2 else plan


def agent(goal, allow, show=lambda line: None):
    """Think, act, check, repeat. Returns the answer and every tool it used."""
    history, used = [{"type": "user_input", "content": goal}], []
    for _ in range(LIMIT):
        steps = ask(history, practice(history), tools=DESCRIPTIONS, system_instruction=RULES)
        history += steps
        calls = [step for step in steps if step["type"] == "function_call"]
        if not calls:
            return text_of(steps), used
        for request in calls:
            name, values = request["name"], request["arguments"]
            if name not in TOOLS:
                result = {"error": "There is no such tool"}
            elif name in ASK_FIRST and not allow(name, values):
                result = {"error": "The person said no. Don't try again."}
            else:
                try:
                    result = TOOLS[name](**values)
                except TypeError:
                    result = {"error": "Wrong inputs for this tool"}
                used.append(name)
            show(f"  {name}({', '.join(f'{k}={str(v)[:40]}' for k, v in values.items())}) -> {str(result)[:70]}")
            history.append({"type": "function_result", "name": name, "call_id": request["id"],
                            "result": [{"type": "text", "text": json.dumps(result, ensure_ascii=False)}]})
    return "I stopped because it was taking too many steps.", used


def permission(name, values):
    print(f"\n  The agent wants to save this:\n  {values.get('text')}")
    try:
        return input("  Allow it? (y/n) ").strip().lower() == "y"
    except EOFError:
        return False


def main():
    goal = sys.argv[1] if len(sys.argv) > 1 else "Plan a cheap Saturday in Delhi"
    print(goal)
    print("\n" + agent(goal, permission, print)[0])


if __name__ == "__main__":
    run(main)
