"""Evaluate structured, evidence-linked triage answers entirely offline."""
import argparse
import json
from pathlib import Path


def distinct_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate JSON field")
    return fields


def read_cases(path):
    records = {}
    with path.open("rb") as stream:
        for line_no, line in enumerate(iter(lambda: stream.readline(65537), b""), 1):
            try:
                if len(line) > 65536:
                    raise ValueError
                record = json.loads(line, object_pairs_hook=distinct_fields)
                key = record["case"]
                if not isinstance(key, str) or not key.strip() or key in records:
                    raise ValueError
                records[key] = record
            except (ValueError, TypeError, KeyError, RecursionError):
                raise ValueError(f"Invalid or duplicate record at line {line_no}") from None
    return records


def claims(record):
    """A fact is supported only when both the fact ID and the cited line match."""
    facts = record.get("facts")
    if not isinstance(facts, list):
        raise ValueError("Expected a list of facts")
    pairs = set()
    for fact in facts:
        if not isinstance(fact, dict) or set(fact) != {"code", "line"}:
            raise ValueError("Invalid fact schema")
        code, line = fact["code"], fact["line"]
        if not isinstance(code, str) or not code.strip() or type(line) is not int or line < 1:
            raise ValueError("Invalid code or citation")
        pairs.add((code, line))
    if len(pairs) != len(facts):
        raise ValueError("Duplicate claims")
    return pairs


def evaluate(reference, answers):
    if not reference or answers.keys() - reference.keys():
        raise ValueError("Expected a nonempty reference and only known case IDs")
    tp = fp = fn = missing = invalid = exact = 0
    for key, case in reference.items():
        expected = claims(case)
        if key not in answers:
            missing += 1
            fn += len(expected)
            continue
        try:
            observed = claims(answers[key])
        except ValueError:
            invalid += 1
            fn += len(expected)
            continue
        tp += len(expected & observed)
        fp += len(observed - expected)
        fn += len(expected - observed)
        exact += observed == expected
    return {
        "cases": len(reference), "missing": missing, "invalid": invalid,
        "exact_case_rate": exact / len(reference),
        "tp": tp, "fp": fp, "fn": fn,
        "precision": tp / (tp + fp) if tp + fp else None,
        "recall": tp / (tp + fn) if tp + fn else None,
        "f1": 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    parser.add_argument("answers", type=Path)
    args = parser.parse_args()
    try:
        result = evaluate(read_cases(args.reference), read_cases(args.answers))
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
