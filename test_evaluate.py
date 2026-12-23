import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from evaluate import claims, evaluate, read_cases


class EvaluationTests(unittest.TestCase):
    fact = {"code": "failed_login", "line": 1}
    truth = {"a": {"facts": [fact]}, "b": {"facts": []}}

    def test_known_answer(self):
        result = evaluate(self.truth, self.truth)
        self.assertEqual((result["f1"], result["exact_case_rate"]), (1, 1))

    def test_wrong_citation_costs_both_precision_and_recall(self):
        result = evaluate(self.truth, {"a": {"facts": [dict(self.fact, line=2)]}})
        self.assertEqual((result["fp"], result["fn"], result["missing"]), (1, 1, 1))
        self.assertEqual(result["f1"], 0)

    def test_unanswered_cases_are_counted(self):
        result = evaluate(self.truth, {"a": {"facts": "no"}})
        self.assertEqual((result["invalid"], result["missing"], result["fn"]), (1, 1, 1))
        self.assertIsNone(result["precision"])

    def test_undefined_metrics(self):
        empty = {"a": {"facts": []}}
        self.assertIsNone(evaluate(empty, empty)["f1"])

    def test_unknown_cases_and_empty_reference(self):
        for expected, predicted in (({}, {}), (self.truth, {"x": {}})):
            with self.assertRaises(ValueError):
                evaluate(expected, predicted)

    def test_invalid_citations(self):
        for facts in ([self.fact, self.fact], [dict(self.fact, line=True)], [None], [{}]):
            with self.assertRaises(ValueError):
                claims({"facts": facts})

    def test_read_jsonl(self):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "cases"
            item = json.dumps({"case": "a", "facts": []}) + "\n"
            path.write_text(item)
            self.assertEqual(read_cases(path)["a"]["facts"], [])
            for invalid in (item * 2, '{"case":"a","case":"b"}', "x" * 65537):
                path.write_text(invalid)
                with self.assertRaises(ValueError):
                    read_cases(path)

    def test_cli_output(self):
        from contextlib import redirect_stdout
        from io import StringIO
        from unittest.mock import patch
        from evaluate import main
        root = Path(__file__).parent / "examples"
        args = ["evaluate.py", str(root / "reference.jsonl"), str(root / "responses.jsonl")]
        with patch("sys.argv", args), redirect_stdout(StringIO()) as output:
            main()
        self.assertEqual(json.loads(output.getvalue())["fp"], 1)
