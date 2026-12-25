# Ten Gemini Projects

![Ten projects from explaining anything to an agent on a web page](docs/cover.jpg)

Ten small projects, from your first question to a tested agent on a web page. Each is one short Python file. Nothing to install, and every one runs **without a key**, using example replies.

## Start

You need [Python](https://www.python.org/downloads/) 3.10 or newer.

```bash
git clone https://github.com/chhavi-gg/ten-gemini-projects.git
cd ten-gemini-projects
python 1_explain.py
```

To use the real model, [get a key](https://aistudio.google.com/apikey) and set it. On Mac or Linux: `export GEMINI_API_KEY="your key"`. In PowerShell: `$env:GEMINI_API_KEY = "your key"`. Real requests can cost money, so check the [price list](https://ai.google.dev/gemini-api/docs/pricing).

## Basic

### 1. Explain anything

![How it works](docs/1.jpg)

```bash
python 1_explain.py "black holes" "a cricket fan"
```

**You learn:** A clear request beats a long one. Say who it's for and how long it should be. [Read the code](1_explain.py)

### 2. Turn a message into a calendar event

![How it works](docs/2.jpg)

```bash
python 2_calendar.py "lunch with Sam on Friday at 1"
```

**You learn:** Ask for data in a fixed shape, and tell the model today's date. [Read the code](2_calendar.py)

### 3. Study buddy

![How it works](docs/3.jpg)

```bash
python 3_study_buddy.py "fractions"
```

**You learn:** The model forgets everything. You send the whole conversation each time. [Read the code](3_study_buddy.py)

## Middle

### 4. Receipt to spreadsheet

![How it works](docs/4.jpg)

```bash
python 4_receipt.py photo.jpg
```

**You learn:** Let the model read. Let your code do the maths and check the total. [Read the code](4_receipt.py)

### 5. Live weather helper

![How it works](docs/5.jpg)

```bash
python 5_weather.py "Do I need an umbrella in Pune tomorrow?"
```

**You learn:** The model can only ask for a tool. Your code decides and runs it. The weather is real, even without a key. [Read the code](5_weather.py)

### 6. Search by meaning

![How it works](docs/6.jpg)

```bash
python 6_search.py "my headset won't turn on"
```

**You learn:** Numbers can stand for meaning. Without a key it matches spelling only. [Read the code](6_search.py)

### 7. Ask your own notes

![How it works](docs/7.jpg)

```bash
python 7_ask_notes.py "When does the lab open?"
```

**You learn:** No source, no answer. Put your own `.md` files in [notes](notes). [Read the code](7_ask_notes.py)

## Advanced

### 8. An agent that asks first

![How it works](docs/8.jpg)

```bash
python 8_agent.py "Plan a cheap Saturday in Delhi"
```

**You learn:** A loop, a step limit, and a yes from you before anything is saved. [Read the code](8_agent.py)

### 9. Test the agent

![How it works](docs/9.jpg)

```bash
python 9_test_agent.py 5
```

**You learn:** Check promises, not exact words. With a real key, run each case five times. [Read the code](9_test_agent.py)

### 10. Put it on a web page

![How it works](docs/10.jpg)

```bash
python 10_web_app.py
```

**You learn:** Keep the key on the server, limit requests, and never show the model's words as code. [Read the code](10_web_app.py)

Then open http://localhost:8000. To put it online, the [Dockerfile](Dockerfile) works with any service that runs containers, such as [Cloud Run](https://docs.cloud.google.com/run/docs/deploying-source-code). Store the key as a [secret](https://docs.cloud.google.com/run/docs/configuring/services/secrets), never in a file.

## If something goes wrong

| You see | Do this |
| --- | --- |
| `Practice mode` | Nothing is wrong. Set a key to use the real model |
| `Gemini said no (400)` or `(403)` | Check the key, with no spaces around it |
| `Gemini said no (404)` | The model changed. Pick one from the [model list](https://ai.google.dev/gemini-api/docs/models) and set `GEMINI_MODEL` |
| `Gemini said no (429)` | You've hit a limit. Wait a minute |

## Check your changes

```bash
python -m unittest
```

These tests use a small stand-in for Gemini, so they're free. Written for `gemini-helium`, December 2026.

Next: [Ten AWS Projects](https://github.com/chhavi-gg/ten-aws-projects) · [Agent From Scratch](https://github.com/chhavi-gg/agent-from-scratch) · [MIT licence](LICENSE)
