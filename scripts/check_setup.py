"""Check the project scaffold without installing analysis dependencies."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
INPUTS = (
    "orders.csv", "customers.csv", "stores.csv", "riders.csv",
    "experiment_assignment.csv", "cost_sheet.json", "cost_rider_by_hour.csv",
)


def questions(path):
    return re.findall(r"^\d+\. .+$", path.read_text(encoding="utf-8"), re.MULTILINE)


def main():
    for name in INPUTS:
        path = ROOT / name
        if not path.is_file() or not path.stat().st_size:
            raise SystemExit(f"Missing or empty input: {name}")

    official = questions(ROOT / "questions.md")
    plan = (ROOT / "PROJECT_PLAN.md").read_text(encoding="utf-8")
    section = plan.partition("#### The 12 official business questions")[2].partition("### M4")[0]
    if len(official) != 12 or re.findall(r"^\d+\. .+$", section, re.MULTILINE) != official:
        raise SystemExit("The plan must match all 12 official questions.")
    for number, question in enumerate(official, 1):
        files = list((ROOT / "sql/answers").glob(f"q{number:02}_*.sql"))
        if len(files) != 1 or files[0].read_text(encoding="utf-8").splitlines()[:1] != [f"-- {question}"]:
            raise SystemExit(f"Check SQL mapping for question {number}")
    print("Setup verified: 7 inputs, 12 questions and 12 SQL mappings.")


if __name__ == "__main__":
    main()
