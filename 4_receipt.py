"""Turn a photo of a receipt into a spreadsheet:  python 4_receipt.py photo.jpg"""
import base64
import csv
import json
import mimetypes
import sys
from decimal import Decimal
from pathlib import Path

from gemini import ask, as_json, run, text_of

SCHEMA = {
    "type": "object",
    "properties": {
        "items": {"type": "array", "items": {"type": "object", "properties": {
            "name": {"type": "string"}, "price": {"type": "string", "description": "Digits only, such as 45.00"}}, "required": ["name", "price"]}},
        "total": {"type": "string", "description": "The total printed on the receipt, digits only"},
    },
    "required": ["items", "total"],
}
PRACTICE = json.dumps({"items": [{"name": "Notebook", "price": "120.00"}, {"name": "Pens, pack of 5", "price": "75.50"},
                                 {"name": "Sticky notes", "price": "60.00"}], "total": "255.50"})


def read_receipt(path):
    picture = {"type": "image", "mime_type": mimetypes.guess_type(path)[0] or "image/jpeg", "data": base64.b64encode(Path(path).read_bytes()).decode()}
    return json.loads(text_of(ask([{"type": "text", "text": "List every item and price on this receipt, and the printed total."}, picture], PRACTICE, **as_json(SCHEMA))))


def check(receipt):
    """The model reads. Your code does the maths."""
    added = sum(Decimal(item["price"]) for item in receipt["items"])
    return added, added == Decimal(receipt["total"])


def main():
    path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "docs" / "receipt.png"
    if not path.is_file():
        sys.exit(f"Can't find {path}")
    receipt = read_receipt(path)
    with open("receipt.csv", "w", newline="", encoding="utf-8-sig") as file:
        csv.writer(file).writerows([["Item", "Price"], *([item["name"], item["price"]] for item in receipt["items"])])
    added, matches = check(receipt)
    for item in receipt["items"]:
        print(f"{item['name']:<20}{item['price']:>10}")
    print(f"{'Added up':<20}{added:>10}\n")
    print("Matches the printed total." if matches else f"The receipt says {receipt['total']}. Check it by eye.", "Saved receipt.csv")


if __name__ == "__main__":
    run(main)
