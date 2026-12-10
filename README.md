# LLM Evaluation Lab: Error Analysis & Quality Metrics

A reproducible, beginner-friendly project for analyzing human-labeled AI response evaluations.

**Scope:** Offline analysis using synthetic records. This project does not call an LLM API, train a model, or claim real-world benchmark performance.

## What it does
- Loads a CSV of human-reviewed AI responses.
- Validates ratings and required columns.
- Calculates pass rate and dimension-level averages.
- Counts failure categories and task types.
- Generates a Markdown report.

## Evaluation dimensions
Human reviewers assign scores from 1 to 5 for instruction adherence, factuality, relevance, clarity, and safety.

Illustrative decision rule:
- **Pass:** mean >= 4.0 and no dimension below 3.
- **Needs review:** mean >= 3.0 but does not meet the pass rule.
- **Fail:** mean < 3.0.

These thresholds are examples, not universal standards.

## Run
Requires Python 3; no third-party packages are needed.

```bash
python src/evaluate.py
```

The report is written to `reports/evaluation_report.md`.

## Dataset and limitations
`data/evaluations.csv` contains synthetic sample records, not employer, customer, or client data. Scores are human-provided labels; the script does not independently verify factuality or safety. A production evaluation program would need task-specific rubrics, reviewer calibration, adjudication, and threshold validation.
