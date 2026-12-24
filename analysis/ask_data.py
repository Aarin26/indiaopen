"""Grounded question answering over the 12 verified SQL results."""
from difflib import SequenceMatcher
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
ANSWERS = ROOT / "data/dashboard/answers.json"


def load_answers() -> list[dict]:
    return json.loads(ANSWERS.read_text(encoding="utf-8"))


def find_answer(message: str, answers: list[dict], previous: int | None = None) -> dict | None:
    text = message.casefold().strip()
    number = re.search(r"\b(?:q|question)\s*(1[0-2]|[1-9])\b", text)
    if number:
        return answers[int(number.group(1)) - 1]
    if previous == 2 and re.search(r"\b(?:bengaluru|mumbai|gurugram|hyderabad)\b", text):
        return answers[1]
    normalized = re.sub(r"[^a-z0-9 ]", " ", text)
    words = set(normalized.split())
    if {"gmv", "city"} <= words and "refund" not in words:
        return answers[1]
    if "repeat" in words and "night" in words:
        return answers[7]
    if "refund" in words and "rate" in words:
        return answers[8]
    if "experiment" in words and ("lift" in words or "free" in words):
        return answers[11]
    if "duplicate" in words or "duplicates" in words:
        return answers[9]
    if "utc" in words:
        return answers[10]
    if "on" in words and "time" in words:
        return answers[4]
    if "average" in words and "order" in words and "value" in words:
        return answers[3]
    if "margin" in words and "city" in words:
        if {"most", "negative"} <= words or "worst" in words:
            return answers[6]
        return None
    if "margin" in words:
        return answers[5]
    if "share" in words and "night" in words:
        return answers[2]
    if len(words) < 3:
        return None
    scores = []
    for item in answers:
        question = re.sub(r"[^a-z0-9 ]", " ", item["question"].casefold())
        scores.append(SequenceMatcher(None, normalized, question).ratio())
    order = sorted(range(len(scores)), key=scores.__getitem__, reverse=True)
    if scores[order[0]] < 0.46 or scores[order[0]] - scores[order[1]] < 0.045:
        return None
    return answers[order[0]]


def respond(message: str, answers: list[dict], previous: int | None = None) -> tuple[str, int | None]:
    item = find_answer(message, answers, previous)
    if item is None:
        return (
            "I can answer the 12 verified business questions. Please ask a more specific "
            "question or enter its number, such as “question 6”.",
            previous,
        )
    rows = item["rows"]
    if item["number"] == 2:
        city = re.search(r"\b(bengaluru|mumbai|gurugram|hyderabad)\b", message.casefold())
        if city:
            rows = [row for row in rows if row[0].casefold() == city.group(1)]
    header = "| " + " | ".join(item["columns"]) + " |"
    rule = "| " + " | ".join(["---"] * len(item["columns"])) + " |"
    body = ["| " + " | ".join(str(value) for value in row) + " |" for row in rows]
    response = "\n".join([
        f"**Question {item['number']} · {item['question']}**",
        "",
        header, rule, *body,
        "",
        "Period follows the official question. Results use cleaned delivered orders "
        "and the project metric definitions.",
        "",
        f"Source SQL · `sql/answers/{item['sql_file']}`",
        "",
        "```sql", item["sql"], "```",
    ])
    return response, item["number"]


if __name__ == "__main__":
    data = load_answers()
    for item in data:
        matched = find_answer(item["question"], data)
        assert matched is not None and matched["number"] == item["number"]
    print("Matched all 12 official questions to their verified SQL results.")
