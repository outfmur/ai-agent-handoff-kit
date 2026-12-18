"""Unit tests for tools/check_round.py. Run: python -m unittest discover -s tests -v"""
import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import check_round as cr  # noqa: E402

EXAMPLES = os.path.join(ROOT, "examples")


def run(prompt, report, *extra):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = cr.main([prompt, report, *extra])
    return code, buf.getvalue()


def write(folder, name, text, bom=False):
    path = os.path.join(folder, name)
    with open(path, "w", encoding="utf-8-sig" if bom else "utf-8") as fh:
        fh.write(text)
    return path


PROMPT = """# Round

## 1. Deliverables

1. Write the parser.
2. Add tests.

## 2. Report

- List changed files.
- End with the status table.
"""


def report_with(rows):
    return ("# Report\n\n## Handoff task status\n\n| ID | Task | Status | Evidence or reason |\n"
            "|---|---|---|---|\n" + "\n".join(rows) + "\n")


GOOD_ROWS = [
    "| 1.1 | Write the parser | done | src/parser.py |",
    "| 1.2 | Add tests | done | tests/test_parser.py |",
    "| 2.1 | List changed files | done | report.md |",
    "| 2.2 | End with the status table | done | report.md |",
]


class ExtractionTests(unittest.TestCase):
    def test_numbered_and_bulleted_items_get_section_ids(self):
        tasks = cr.extract_tasks(PROMPT, "prompt")
        self.assertEqual([t.tid for t in tasks], ["1.1", "1.2", "2.1", "2.2"])

    def test_chinese_sections_and_tail_are_handled(self):
        text = "三、仓库内容\n1. 第一项\n2. 第二项\n\n在执行每一个步骤前都要先查\n1. 是否偏离？\n2. 是否违背？\n"
        tasks = cr.extract_tasks(text, "prompt")
        self.assertEqual([t.tid for t in tasks], ["3.1", "3.2"])

    def test_items_inside_code_blocks_are_ignored(self):
        text = "## 1. Scope\n\n```\n1. not a task\n```\n\n1. real task\n"
        self.assertEqual([t.text for t in cr.extract_tasks(text, "prompt")], ["real task"])


class StatusTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.prompt = write(self.tmp.name, "prompt.md", PROMPT)

    def tearDown(self):
        self.tmp.cleanup()

    def check_rows(self, rows):
        return run(self.prompt, write(self.tmp.name, "report.md", report_with(rows)))

    def test_all_good(self):
        code, out = self.check_rows(GOOD_ROWS)
        self.assertEqual(code, 0, out)

    def test_chinese_statuses_accepted(self):
        rows = list(GOOD_ROWS)
        rows[1] = "| 1.2 | Add tests | 已完成 | tests/test_parser.py |"
        rows[2] = "| 2.1 | List changed files | 转入下一轮 | |"
        code, out = self.check_rows(rows)
        self.assertEqual(code, 0, out)

    def test_missing_row(self):
        code, out = self.check_rows(GOOD_ROWS[:3])
        self.assertEqual(code, 1)
        self.assertIn("missing row for task 2.2", out)

    def test_invalid_status(self):
        rows = list(GOOD_ROWS)
        rows[0] = "| 1.1 | Write the parser | in progress | src/parser.py |"
        code, out = self.check_rows(rows)
        self.assertEqual(code, 1)
        self.assertIn("invalid status", out)

    def test_done_without_evidence(self):
        rows = list(GOOD_ROWS)
        rows[0] = "| 1.1 | Write the parser | done | |"
        code, out = self.check_rows(rows)
        self.assertEqual(code, 1)
        self.assertIn("'done' without a commit id or file path", out)

    def test_dropped_needs_reason(self):
        rows = list(GOOD_ROWS)
        rows[1] = "| 1.2 | Add tests | dropped | |"
        code, out = self.check_rows(rows)
        self.assertEqual(code, 1)
        self.assertIn("'dropped' without a reason", out)
        rows[1] = "| 1.2 | Add tests | dropped | covered by existing tests |"
        code, out = self.check_rows(rows)
        self.assertEqual(code, 0, out)

    def test_empty_status(self):
        rows = list(GOOD_ROWS)
        rows[3] = "| 2.2 | End with the status table | | |"
        code, out = self.check_rows(rows)
        self.assertEqual(code, 1)
        self.assertIn("empty status", out)

    def test_no_table(self):
        code, out = run(self.prompt, write(self.tmp.name, "report.md", "# Report\n\nNothing here.\n"))
        self.assertEqual(code, 1)
        self.assertIn("no handoff-status table", out)

    def test_bom_prompt_is_read(self):
        prompt = write(self.tmp.name, "bom.md", PROMPT, bom=True)
        code, out = run(prompt, write(self.tmp.name, "report.md", report_with(GOOD_ROWS)))
        self.assertEqual(code, 0, out)

    def test_kickoff_tasks_are_required(self):
        kickoff = write(self.tmp.name, "kickoff.md", "## 1. Open items\n\n1. Merge the pending pull request.\n")
        report = write(self.tmp.name, "report.md", report_with(GOOD_ROWS))
        code, out = run(self.prompt, report, "--kickoff", kickoff)
        self.assertEqual(code, 1)
        self.assertIn("missing row for task K.1.1", out)

    def test_missing_file_returns_2(self):
        err = io.StringIO()
        old = sys.stderr
        sys.stderr = err
        try:
            with redirect_stdout(io.StringIO()):
                code = cr.main([os.path.join(self.tmp.name, "nope.md"), self.prompt])
        finally:
            sys.stderr = old
        self.assertEqual(code, 2)


class ExampleTests(unittest.TestCase):
    def test_passing_example(self):
        d = os.path.join(EXAMPLES, "synthetic-pass")
        code, out = run(os.path.join(d, "prompt.md"), os.path.join(d, "report.md"))
        self.assertEqual(code, 0, out)

    def test_gaps_example(self):
        d = os.path.join(EXAMPLES, "synthetic-gaps")
        code, out = run(os.path.join(d, "prompt.md"), os.path.join(d, "report.md"))
        self.assertEqual(code, 1, out)
        for needle in ("missing row for task 2.4", "invalid status", "without a reason",
                       "without a commit id or file path", "empty status", "missing row for task 3.3"):
            self.assertIn(needle, out)


class ExtraCheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.prompt = write(self.tmp.name, "prompt.md", PROMPT)

    def tearDown(self):
        self.tmp.cleanup()

    def test_default_ignores_duplicate_rows(self):
        rows = GOOD_ROWS + ["| 1.1 | Write the parser | not done | later |"]
        code, out = run(self.prompt, write(self.tmp.name, "report.md", report_with(rows)))
        self.assertEqual(code, 0, out)
        self.assertNotIn("duplicate", out)

    def test_duplicate_warn_keeps_exit_zero(self):
        rows = GOOD_ROWS + ["| 1.1 | Write the parser | not done | later |"]
        code, out = run(self.prompt, write(self.tmp.name, "report.md", report_with(rows)),
                        "--duplicate-check", "warn")
        self.assertEqual(code, 0, out)
        self.assertIn("warning: duplicate rows for task 1.1", out)

    def test_duplicate_error_fails(self):
        rows = GOOD_ROWS + ["| 1.1 | Write the parser | not done | later |"]
        code, out = run(self.prompt, write(self.tmp.name, "report.md", report_with(rows)),
                        "--duplicate-check", "error")
        self.assertEqual(code, 1, out)
        self.assertIn("duplicate rows for task 1.1", out)

    def test_quota_record_required(self):
        report = write(self.tmp.name, "report.md", report_with(GOOD_ROWS))
        code, out = run(self.prompt, report, "--require-quota-record")
        self.assertEqual(code, 1, out)
        self.assertIn("no line naming the model", out)
        with_quota = report_with(GOOD_ROWS) + "\nModel: example-model, mode: high. Weekly quota unchanged.\n"
        code, out = run(self.prompt, write(self.tmp.name, "report2.md", with_quota), "--require-quota-record")
        self.assertEqual(code, 0, out)


if __name__ == "__main__":
    unittest.main()
