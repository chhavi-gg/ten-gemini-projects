"""Give the model a tool with live facts:  python 5_weather.py "Do I need an umbrella in Pune tomorrow?" """
import json
import sys
import urllib.parse
import urllib.request

from gemini import ask, call, run, text_of

TOOL = {"type": "function", "name": "get_weather", "description": "Tomorrow's weather for a city.",
        "parameters": {"type": "object", "properties": {"city": {"type": "string"}}, "required": ["city"]}}


def fetch(url, **query):
    with urllib.request.urlopen(f"{url}?{urllib.parse.urlencode(query)}", timeout=15) as response:
        return json.load(response)


def get_weather(city):
    """Live data from Open-Meteo. It needs no key."""
    try:
        places = fetch("https://geocoding-api.open-meteo.com/v1/search", name=city, count=1).get("results")
        if not places:
            return {"error": f"No city called {city}"}
        day = fetch("https://api.open-meteo.com/v1/forecast", latitude=places[0]["latitude"], longitude=places[0]["longitude"],
                    daily="precipitation_probability_max,temperature_2m_max", timezone="auto", forecast_days=2)["daily"]
        return {"city": places[0]["name"], "rain_chance": day["precipitation_probability_max"][1], "high": day["temperature_2m_max"][1]}
    except (OSError, KeyError, IndexError, ValueError):
        return {"error": "The weather service didn't answer"}


def practice(history):
    if len(history) == 1:
        return call("get_weather", city="Delhi")
    facts = json.loads(history[-1]["result"][0]["text"])
    if "error" in facts:
        return f"I couldn't check: {facts['error']}."
    return f"{'Take an umbrella' if facts['rain_chance'] >= 50 else 'No umbrella needed'}. {facts['city']} has a {facts['rain_chance']}% chance of rain tomorrow, with a high of {facts['high']}°C."


def answer(question):
    history = [{"type": "user_input", "content": question}]
    for _ in range(4):  # Always have a limit.
        steps = ask(history, practice(history), tools=[TOOL])
        history += steps
        calls = [step for step in steps if step["type"] == "function_call"]
        if not calls:
            return text_of(steps)
        for request in calls:  # The model only asks. Your code decides and runs it.
            facts = get_weather(str(request["arguments"].get("city", "")))
            print(f"  looks up: {facts}")
            history.append({"type": "function_result", "name": request["name"], "call_id": request["id"],
                            "result": [{"type": "text", "text": json.dumps(facts)}]})
    return "I couldn't finish that."


def main():
    question = sys.argv[1] if len(sys.argv) > 1 else "Do I need an umbrella in Delhi tomorrow?"
    print(question)
    print(answer(question))


if __name__ == "__main__":
    run(main)
