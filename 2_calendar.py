"""Turn a message into a calendar event:  python 2_calendar.py "lunch with Sam on Friday at 1" """
import json
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

from gemini import ask, as_json, run, text_of

MESSAGE = "hey can we meet thursday 4pm at the library? need about an hour to plan the workshop"
SCHEMA = {
    "type": "object",
    "properties": {
        "title": {"type": "string"},
        "start": {"type": "string", "description": "Local time, such as 2026-12-31T16:00"},
        "minutes": {"type": "integer"},
        "place": {"type": "string", "description": "Empty if none is given"},
    },
    "required": ["title", "start", "minutes", "place"],
}


def read_event(message, today):
    thursday = today + timedelta((3 - today.weekday()) % 7 or 7)
    practice = json.dumps({"title": "Plan the workshop", "start": f"{thursday}T16:00", "minutes": 60, "place": "Library"})
    # The model doesn't know today's date, so "Thursday" means nothing until you say it.
    return json.loads(text_of(ask(f"Today is {today:%A %d %B %Y}. Find the event in this message:\n{message}", practice, **as_json(SCHEMA))))


def calendar_file(event, now):
    def safe(text):
        return text.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\r", "").replace("\n", "\\n")

    start = datetime.fromisoformat(event["start"]).replace(tzinfo=None)  # Fails loudly if the model's date isn't real.
    end = start + timedelta(minutes=event["minutes"])
    return "\r\n".join(["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Ten Gemini Projects//EN", "BEGIN:VEVENT",
                        f"UID:{start:%Y%m%dT%H%M}-{abs(hash(event['title']))}@example.com", f"DTSTAMP:{now:%Y%m%dT%H%M%S}Z",
                        f"DTSTART:{start:%Y%m%dT%H%M%S}", f"DTEND:{end:%Y%m%dT%H%M%S}",
                        f"SUMMARY:{safe(event['title'])}", f"LOCATION:{safe(event['place'])}", "END:VEVENT", "END:VCALENDAR", ""])


def main():
    from datetime import timezone
    event = read_event(sys.argv[1] if len(sys.argv) > 1 else MESSAGE, date.today())
    Path("event.ics").write_bytes(calendar_file(event, datetime.now(timezone.utc)).encode())
    print(f"{event['title']}, {event['start'].replace('T', ' at ')}, {event['minutes']} minutes, {event['place'] or 'no place given'}")
    print("Saved event.ics. Open it to add the event to your calendar.")


if __name__ == "__main__":
    run(main)
