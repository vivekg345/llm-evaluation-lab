#!/usr/bin/env python3
"""Analyze human-labeled LLM response evaluations using Python's standard library."""
import csv
from collections import Counter
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / "data" / "evaluations.csv"
OUTPUT = ROOT / "reports" / "evaluation_report.md"
DIMENSIONS = ["instruction_adherence", "factuality", "relevance", "clarity", "safety"]
REQUIRED = ["evaluation_id", "task_type", "error_category", *DIMENSIONS]


def parse_score(value, row_id, field):
    try:
        score = int(value)
    except (TypeError, ValueError):
        raise ValueError(f"{row_id}: {field} must be an integer from 1 to 5")
    if not 1 <= score <= 5:
        raise ValueError(f"{row_id}: {field} must be between 1 and 5")
    return score


def classify(scores):
    avg = mean(scores.values())
    if avg >= 4.0 and min(scores.values()) >= 3:
        return "Pass"
    if avg >= 3.0:
        return "Needs review"
    return "Fail"


def load_records():
    with INPUT.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        missing = [col for col in REQUIRED if col not in (reader.fieldnames or [])]
        if missing:
            raise ValueError("Missing columns: " + ", ".join(missing))
        records = []
        for row in reader:
            scores = {d: parse_score(row[d], row["evaluation_id"], d) for d in DIMENSIONS}
            records.append({
                "id": row["evaluation_id"],
                "task_type": row["task_type"],
                "error_category": row["error_category"].strip() or "None",
                "scores": scores,
                "outcome": classify(scores),
            })
    return records


def build_report(records):
    outcomes = Counter(r["outcome"] for r in records)
    errors = Counter(r["error_category"] for r in records if r["error_category"] != "None")
    tasks = Counter(r["task_type"] for r in records)
    averages = {d: mean(r["scores"][d] for r in records) for d in DIMENSIONS}
    total = len(records)
    lines = [
        "# LLM Evaluation Report", "",
        f"- Evaluations analyzed: **{total}**",
        f"- Pass rate: **{outcomes['Pass'] / total:.1%}**",
        f"- Needs review: **{outcomes['Needs review']}**",
        f"- Fail: **{outcomes['Fail']}**", "",
        "## Average score by dimension", "",
        "| Dimension | Average (out of 5) |", "|---|---:|",
    ]
    lines += [f"| {d.replace('_', ' ').title()} | {averages[d]:.2f} |" for d in DIMENSIONS]
    lines += ["", "## Error categories", ""]
    if errors:
        lines += ["| Category | Count |", "|---|---:|"]
        lines += [f"| {name} | {count} |" for name, count in errors.most_common()]
    else:
        lines.append("No error categories recorded.")
    lines += ["", "## Task types", "", "| Task type | Count |", "|---|---:|"]
    lines += [f"| {name} | {count} |" for name, count in tasks.most_common()]
    lines += [
        "", "## Interpretation", "",
        "Use these results to identify where reviewer coaching, rubric clarification, or deeper investigation may help. "
        "Category counts show frequency in this sample; they do not establish root cause.",
        "", "## Method and limitations", "",
        "Scores are human-provided labels on a 1–5 scale. Outcomes use the illustrative thresholds in the README. "
        "The dataset is synthetic. This report does not independently verify factuality or safety.", ""
    ]
    return "\n".join(lines)


def main():
    records = load_records()
    if not records:
        raise SystemExit("Dataset is empty.")
    report = build_report(records)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(report, encoding="utf-8")
    print(report)
    print(f"\nSaved report to: {OUTPUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
