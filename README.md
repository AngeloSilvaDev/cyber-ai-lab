# Cyber AI Lab · Evidence attribution

[![Tests](https://github.com/PROLX368/cyber-ai-lab/actions/workflows/tests.yml/badge.svg)](https://github.com/PROLX368/cyber-ai-lab/actions/workflows/tests.yml)

[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)

Score structured security triage responses against independently labeled evidence. Python 3.11+ with the standard library is sufficient. The evaluator runs offline and never contacts a model.

    python3 evaluate.py examples/reference.jsonl examples/responses.jsonl
    python3 -m unittest discover -v

```mermaid
flowchart LR
  Reference --> Compare
  Responses --> Compare
  Compare --> Counts --> Metrics
```

## Evaluation contract

Use one JSON object per line, up to 65,536 bytes including its newline. Each unique case ID identifies a list of facts. A fact contains a code from your annotation guide and a positive, one-based line number. Store hypotheses and recommendations outside the facts list. Only the code and line pair is scored. Keep the reference private when collecting model responses.

A wrong citation produces one false positive and one false negative. Missing cases and invalid fact lists miss all expected facts and reduce the exact case rate. Duplicate case IDs, stray cases and malformed JSON stop evaluation. Empty denominators yield JSON null. Inspect the missing and invalid counts alongside micro-averaged F1. The tool does not evaluate free-form reasoning or the quality of the reference labels.

The example is deliberately imperfect and hand-written. It returns one correct claim, one wrong citation and one missing case, with F1 of 0.4. This checks the evaluator. A model evaluation requires a separately collected answer file and held-out annotations.

## Installation and tests

From the checkout, run `python3 -m unittest discover -v`. Python 3.11+ includes all runtime dependencies. The GitHub Actions workflow runs the offline suite on Python 3.11 and 3.14.

## Security and limitations

Use synthetic or redacted fixtures for demos. Protect held-out labels, source evidence and any generated responses containing sensitive text. This CLI has no web interface.


## Version

0.1.0

## Local verification

8 tests passed on Python 3.14 with disposable data and network isolation, including incorrect citations, missing responses and invalid evidence.

## Author

Angelo Lucas · [PROLX368](https://github.com/PROLX368)
