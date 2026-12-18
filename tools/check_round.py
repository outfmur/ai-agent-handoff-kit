#!/usr/bin/env python3
"""check_round.py: check that a round report's handoff-status table covers every task in the prompt.

Usage:
    python tools/check_round.py PROMPT REPORT [--kickoff KICKOFF_DOC ...]
        [--duplicate-check off|warn|error] [--require-quota-record]

The prompt (and any kickoff documents) are scanned for task items: numbered or
bulleted lines that sit under a numbered section heading such as "## 3. Scope"
or "三、仓库内容". The task table near the end of the report, under a heading
containing "Handoff task status" or "交接任务完成状态", is then checked:

  * every task item appears as a row, matched by task id ("3.2" or "三.2");
  * every status is one of: done, not done, carried over, dropped
    (Chinese equivalents 已完成, 未完成, 转入下一轮 / 转下轮, 放弃 are accepted);
  * every "dropped" row gives a reason;
  * every "done" row names a commit id, a pull request, or a file path;
  * a row with an empty status is reported.

Prints the gaps it found. Exit code 0 when there are no gaps, 1 when there
are gaps, 2 on a usage or file error.

Optional extra checks (added after the first release):

  * --duplicate-check warn|error reports a task id that appears in more than
    one row of the status table, because the first row silently wins. The
    default is off, which keeps the original behaviour.
  * --require-quota-record reports a report that has no line naming its model
    or its quota use, so that every round log can record model, mode, session
    length and plan. Off by default.

What this script cannot check: whether the work drifted from the round's
focus, whether the evidence is real, or whether earlier work was found and
reused. Those need a reviewer who reads the report against the prompt.

Python standard library only.
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field

CN_NUM = {"零": 0, "一": 1, "二": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7,
          "八": 8, "九": 9, "十": 10, "十一": 11, "十二": 12}

CN_SECTION_RE = re.compile(r"^\s*(?:#{1,6}\s*)?(?P<cn>[一二三四五六七八九十零]{1,2})、")
NUM_SECTION_RE = re.compile(
    r"^\s*#{1,6}\s*(?P<num>\d{1,2})[\.、．]?\s+(?=[A-Za-z\u4e00-\u9fff\[\(（])"
)
ITEM_RE = re.compile(r"^\s*(?:\d+[\.\)]|[-*+])\s+(?:\[[ xX]\]\s*)?(?P<text>\S.*)$")
TAIL_RE = re.compile(
    r"^\s*(?:Before (?:each|every) step|After (?:each|every) step|在执行每一个步骤前|每一步做完自查)",
    re.IGNORECASE,
)
TABLE_HEADING_RE = re.compile(r"(handoff task status|交接任务完成状态)", re.IGNORECASE)

STATUS_MAP = {
    "done": "done", "completed": "done", "已完成": "done", "完成": "done",
    "not done": "not done", "notdone": "not done", "未完成": "not done",
    "carried over": "carried over", "carry over": "carried over",
    "carried forward": "carried over", "转入下一轮": "carried over",
    "转下轮": "carried over", "转入以后": "carried over",
    "dropped": "dropped", "abandoned": "dropped", "放弃": "dropped",
}

ID_RE = re.compile(
    r"^\s*[\[\(（]?\s*(?:(?P<cn>[一二三四五六七八九十零]{1,2})|(?P<num>\d{1,2}))"
    r"\s*[\.．\-]\s*(?P<item>\d{1,3})"
)
BARE_ID_RE = re.compile(r"^\s*[\[\(（]?\s*(?P<num>\d{1,3})\s*[\]\)）]?\.?\s*$")
COMMIT_RE = re.compile(
    r"(?<![0-9A-Za-z])(?=[0-9a-f]{7,40}(?![0-9A-Za-z]))"
    r"(?=[0-9a-f]*[0-9])(?=[0-9a-f]*[a-f])[0-9a-f]{7,40}"
)
FILE_RE = re.compile(
    r"[\w\-./\\]+\.[A-Za-z][A-Za-z0-9]{0,5}\b"   # name.ext
    r"|[\w\-.]+/[\w\-./]+"                       # dir/file
    r"|PR\s*#\s*\d+|#\d+\b",                      # pull request reference
    re.IGNORECASE,
)
EMPTY_CELLS = {"", "-", "—", "–", "n/a", "na", "none", "无", "/", "tbd"}


@dataclass
class Task:
    tid: str
    text: str
    source: str


@dataclass
class Row:
    tid: str | None
    status_raw: str
    evidence: str
    line_no: int
    cells: list = field(default_factory=list)


def read_text(path: str) -> str:
    with open(path, "r", encoding="utf-8-sig") as fh:
        return fh.read()


def extract_tasks(text: str, source: str, prefix: str = "") -> list[Task]:
    """Numbered or bulleted items under numbered section headings."""
    tasks: list[Task] = []
    section: int | None = None
    count = 0
    in_code = False
    for line in text.splitlines():
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        if TAIL_RE.match(line):
            break
        m = CN_SECTION_RE.match(line)
        if m:
            num = CN_NUM.get(m.group("cn"), 0)
            if num:
                section, count = num, 0
                continue
        m = NUM_SECTION_RE.match(line)
        if m and int(m.group("num")):
            section, count = int(m.group("num")), 0
            continue
        if section is None:
            continue
        im = ITEM_RE.match(line)
        if im:
            count += 1
            tasks.append(Task(f"{prefix}{section}.{count}", im.group("text").strip(), source))
    return tasks


def normalize_id(cell: str) -> str | None:
    m = ID_RE.match(cell.replace("`", ""))
    if not m:
        return None
    sec = CN_NUM.get(m.group("cn"), 0) if m.group("cn") else int(m.group("num"))
    return f"{sec}.{int(m.group('item'))}"


def normalize_status(cell: str) -> str:
    s = cell.replace("`", "").replace("*", "").strip().lower()
    s = re.sub(r"\s+", " ", s)
    s = re.split(r"[\(（]", s)[0].strip()
    return STATUS_MAP.get(s, s)


def split_row(line: str) -> list[str]:
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|"):
        body = body[:-1]
    return [c.strip() for c in body.split("|")]


def is_separator(cells: list[str]) -> bool:
    return any(cells) and all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c)


def col_index(header: list[str], names: tuple[str, ...]) -> int | None:
    for idx, h in enumerate(header):
        hl = h.lower()
        if any(n in hl for n in names):
            return idx
    return None


def parse_rows(header: list[str], block: list[tuple[int, list[str]]]) -> list[Row]:
    status_i = col_index(header, ("status", "状态"))
    id_i = col_index(header, ("id", "no.", "编号", "#"))
    ev_i = col_index(header, ("evidence", "commit", "file", "reason", "note",
                              "证据", "提交", "文件", "原因", "理由", "备注"))
    rows: list[Row] = []
    for line_no, cells in block:
        if is_separator(cells):
            continue
        tid = None
        if id_i is not None and id_i < len(cells):
            tid = normalize_id(cells[id_i])
            if tid is None:
                bm = BARE_ID_RE.match(cells[id_i])
                if bm:
                    tid = bm.group("num")
        if tid is None:
            for c in cells:
                tid = normalize_id(c)
                if tid:
                    break
        status = cells[status_i] if status_i is not None and status_i < len(cells) else ""
        if ev_i is not None and ev_i < len(cells):
            evidence = cells[ev_i]
        else:
            evidence = " ".join(c for k, c in enumerate(cells) if k not in (status_i, id_i))
        rows.append(Row(tid, status, evidence, line_no, cells))
    return rows


def find_status_table(report: str) -> tuple[list[str], list[Row]] | None:
    lines = report.splitlines()
    start = None
    for i, line in enumerate(lines):
        if TABLE_HEADING_RE.search(line) and not line.strip().startswith("|"):
            start = i  # keep the last such heading
    i = start if start is not None else 0
    while i < len(lines):
        if lines[i].strip().startswith("|"):
            block = []
            j = i
            while j < len(lines) and lines[j].strip().startswith("|"):
                block.append((j + 1, split_row(lines[j])))
                j += 1
            header = block[0][1]
            if any("status" in h.lower() or "状态" in h for h in header):
                return header, parse_rows(header, block[1:])
            i = j
            continue
        i += 1
    return None


def has_evidence(text: str) -> bool:
    t = text.replace("`", "").strip()
    if t.lower() in EMPTY_CELLS:
        return False
    return bool(COMMIT_RE.search(t) or FILE_RE.search(t))


def has_reason(text: str) -> bool:
    t = text.replace("`", "").strip()
    t = re.sub(r"^(reason|原因|理由)\s*[:：]?\s*", "", t, flags=re.IGNORECASE)
    return t.lower() not in EMPTY_CELLS


def shorten(text: str, n: int = 70) -> str:
    text = re.sub(r"\s+", " ", text)
    return text if len(text) <= n else text[: n - 3] + "..."


def check(tasks: list[Task], table: tuple[list[str], list[Row]] | None) -> list[str]:
    if table is None:
        return ["no handoff-status table found in the report"]
    rows = table[1]
    by_id: dict[str, Row] = {}
    for r in rows:
        if r.tid and r.tid not in by_id:
            by_id[r.tid] = r
    gaps: list[str] = []
    for t in tasks:
        key = t.tid
        row = by_id.get(key)
        if row is None and not key.startswith("K."):
            item = key.split(".")[1]
            same = [x for x in tasks if not x.tid.startswith("K.") and x.tid.split(".")[1] == item]
            if item in by_id and len(same) == 1:
                row = by_id[item]
        label = f"{t.tid} ({t.source}): {shorten(t.text)}"
        if row is None:
            gaps.append(f"missing row for task {label}")
            continue
        status = normalize_status(row.status_raw)
        if status == "":
            gaps.append(f"empty status for task {label} (report line {row.line_no})")
        elif status not in ("done", "not done", "carried over", "dropped"):
            gaps.append(
                f"invalid status '{row.status_raw.strip()}' for task {label} (report line {row.line_no})"
            )
        elif status == "done" and not has_evidence(row.evidence):
            gaps.append(
                f"'done' without a commit id or file path for task {label} (report line {row.line_no})"
            )
        elif status == "dropped" and not has_reason(row.evidence):
            gaps.append(f"'dropped' without a reason for task {label} (report line {row.line_no})")
    return gaps


QUOTA_RE = re.compile(r"(quota|\bmodel\b|模型|额度)", re.IGNORECASE)


def find_duplicates(table: tuple[list[str], list[Row]] | None) -> list[str]:
    if table is None:
        return []
    seen: dict[str, list[int]] = {}
    for r in table[1]:
        if r.tid:
            seen.setdefault(r.tid, []).append(r.line_no)
    out = []
    for tid, lines in seen.items():
        if len(lines) > 1:
            where = ", ".join(str(n) for n in lines)
            out.append(f"duplicate rows for task {tid} (report lines {where}); only the first row is checked")
    return out


def has_quota_record(report: str) -> bool:
    return any(QUOTA_RE.search(line) for line in report.splitlines())


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Check a round report's handoff-status table against the prompt's task list."
    )
    ap.add_argument("prompt")
    ap.add_argument("report")
    ap.add_argument("--kickoff", action="append", default=[],
                    help="kickoff document whose task items must also appear (repeatable)")
    ap.add_argument("--duplicate-check", choices=("off", "warn", "error"), default="off",
                    help="report task ids that appear more than once in the status table")
    ap.add_argument("--require-quota-record", action="store_true",
                    help="report a report that never mentions its model or quota use")
    args = ap.parse_args(argv)
    try:
        tasks = extract_tasks(read_text(args.prompt), "prompt")
        for k, path in enumerate(args.kickoff, 1):
            tasks += extract_tasks(read_text(path), f"kickoff {k}", prefix="K.")
        report = read_text(args.report)
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    table = find_status_table(report)
    gaps = check(tasks, table)
    notes: list[str] = []
    if args.duplicate_check != "off":
        dups = find_duplicates(table)
        if args.duplicate_check == "error":
            gaps += dups
        else:
            notes += dups
    if args.require_quota_record and not has_quota_record(report):
        gaps.append("no line naming the model or quota use (--require-quota-record)")
    print(f"tasks found in prompt and kickoff documents: {len(tasks)}")
    print(f"rows in status table: {0 if table is None else len(table[1])}")
    for n in notes:
        print(f"  warning: {n}")
    if gaps:
        print(f"gaps: {len(gaps)}")
        for g in gaps:
            print(f"  - {g}")
        return 1
    print("gaps: 0")
    print("OK: every task appears with a valid status and the required evidence or reason.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
