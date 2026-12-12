#!/usr/bin/env python3
# Copyright (c) Meta Platforms, Inc. and affiliates.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""update_problem.py — safe, canonical writer for docs/problem_log.md.

Companion to list_problems.py. Uses the SAME separator-tolerant entry split
(`^## P-NNN<anything>$`) so it always edits the right entry and the FIRST
`**Status:**` line only — the rule the vr-game skills stress. Prefer this over a
hand-written Edit: it is em-dash-safe, preserves the rest of the entry, and
appends dated notes instead of clobbering history.

NOTE — policy still lives in the hz-unity-vr-game-bug-report skill. This tool is purely
mechanical; it does NOT enforce WHO may set WHAT (e.g. in Orchestrator Mode only
the orchestrator sets FIX SUBMITTED). Honor those gates before calling it.

Subcommands:
    set-status P-NNN "STATUS" [--note "text"] [--date YYYY-MM-DD]
        Replace the value of the entry's first **Status:** line. With --note the
        line becomes  "STATUS (DATE) — note"  (DATE defaults to today); without a
        note it becomes bare "STATUS". The line prefix ("- **Status:** ") is kept.

    add "Title" --priority P1|P2|P3 --severity TEXT --scene TEXT
        --root TEXT --symptom TEXT [--fix TEXT] [--date YYYY-MM-DD]
        Append a new OPEN problem with the next P-number (max across log+archive
        + 1, zero-padded). Prints the new id.

    archive P-NNN [--force]
        Move a VERIFIED/CLOSED entry from the log to problem_log_archive.md.
        Refuses a non-terminal entry unless --force.

Options (all subcommands): --log PATH (default docs/problem_log.md),
                           --archive PATH (default docs/problem_log_archive.md)
Exit: 0 ok; 2 log/entry not found or refused.
"""

import argparse
import datetime
import os
import re
import sys

HEADER_SPLIT = re.compile(r"(?m)^(##\s+P-\d+\b.*)$")
STATUS_LINE = re.compile(r"(?m)^(\s*-?\s*\*\*Status:\*\*\s*).*$")
PID_IN_HEADER = re.compile(r"##\s+(P-\d+)")
# Header-anchored P-number (for next-number). MUST NOT match P-NNN mentioned in prose (e.g.
# a "Related: P-053" reference), or a forward-reference would poison the next assigned number.
HEADER_NUM = re.compile(r"(?m)^##\s+P-(\d+)\b")


def read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except FileNotFoundError:
        return None
    except OSError as e:
        # Distinguish not-found from permission/other errors for clearer messages.
        import errno

        if e.errno == errno.ENOENT:
            return None
        # Re-raise other OSErrors (permission denied, is-a-directory, etc.) so callers
        # can surface a specific error instead of treating as "log not found".
        raise


def write(path, text):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(text)
    os.replace(tmp, path)


def split_entries(txt):
    """-> (preamble, [[header, body], ...]).  join = preamble + ''.join(h+b)."""
    parts = HEADER_SPLIT.split(txt)
    preamble = parts[0]
    entries = []
    for i in range(1, len(parts), 2):
        body = parts[i + 1] if i + 1 < len(parts) else ""
        entries.append([parts[i], body])
    return preamble, entries


def join_entries(preamble, entries):
    return preamble + "".join(h + b for h, b in entries)


def find_entry(entries, pid):
    for idx, (header, _body) in enumerate(entries):
        m = PID_IN_HEADER.match(header)
        if m and m.group(1) == pid:
            return idx
    return -1


def status_word(body):
    m = re.search(r"\*\*Status:\*\*\s*\**\s*([A-Za-z]+)", body)
    return m.group(1).upper() if m else ""


def next_number(*texts):
    hi = 0
    for t in texts:
        if not t:
            continue
        for m in HEADER_NUM.finditer(
            t
        ):  # only real problem headers, not prose references
            hi = max(hi, int(m.group(1)))
    return hi + 1


# ----------------------------------------------------------------------------- set-status
def cmd_set_status(args):
    try:
        txt = read(args.log)
    except OSError as e:
        sys.stderr.write("update_problem: cannot read log %s: %s\n" % (args.log, e))
        return 2
    if txt is None:
        sys.stderr.write("update_problem: log not found: %s\n" % args.log)
        return 2
    preamble, entries = split_entries(txt)
    idx = find_entry(entries, args.pid)
    if idx < 0:
        sys.stderr.write("update_problem: %s not found in %s\n" % (args.pid, args.log))
        return 2

    value = args.status.strip()
    if args.note:
        date = args.date or datetime.date.today().isoformat()
        value = "%s (%s) — %s" % (value, date, args.note.strip())
    elif args.date:
        value = "%s (%s)" % (value, args.date)

    header, body = entries[idx]
    new_body, n = STATUS_LINE.subn(lambda m: m.group(1) + value, body, count=1)
    if n == 0:
        sys.stderr.write(
            "update_problem: %s has no **Status:** line to update\n" % args.pid
        )
        return 2
    entries[idx][1] = new_body
    write(args.log, join_entries(preamble, entries))
    print("%s -> %s" % (args.pid, value))
    return 0


# -----------------------------------------------------------------------------
def cmd_add(args):
    try:
        txt = read(args.log)
    except OSError as e:
        sys.stderr.write("update_problem: cannot read log %s: %s\n" % (args.log, e))
        return 2
    if txt is None:
        sys.stderr.write("update_problem: log not found: %s\n" % args.log)
        return 2
    try:
        archive = read(args.archive) or ""
    except OSError as e:
        sys.stderr.write(
            "update_problem: cannot read archive %s: %s\n" % (args.archive, e)
        )
        return 2
    num = next_number(txt, archive)
    pid = "P-%03d" % num
    date = args.date or datetime.date.today().isoformat()
    entry = (
        "\n## %s: %s\n\n"
        "- **Date:** %s\n"
        "- **Priority:** %s\n"
        "- **Severity:** %s\n"
        "- **Scene:** %s\n"
        "- **Root Cause:** %s\n"
        "- **Symptom:** %s\n"
        "- **Fix needed:** %s\n"
        "- **Status:** OPEN\n"
    ) % (
        pid,
        args.title,
        date,
        args.priority,
        args.severity,
        args.scene,
        args.root,
        args.symptom,
        args.fix or "TBD",
    )
    if not txt.endswith("\n"):
        txt += "\n"
    write(args.log, txt + entry)
    print(pid)
    return 0


# -----------------------------------------------------------------------------
def cmd_archive(args):
    try:
        txt = read(args.log)
    except OSError as e:
        sys.stderr.write("update_problem: cannot read log %s: %s\n" % (args.log, e))
        return 2
    if txt is None:
        sys.stderr.write("update_problem: log not found: %s\n" % args.log)
        return 2
    preamble, entries = split_entries(txt)
    idx = find_entry(entries, args.pid)
    if idx < 0:
        sys.stderr.write("update_problem: %s not found in %s\n" % (args.pid, args.log))
        return 2
    header, body = entries[idx]
    st = status_word(body)
    if st not in ("VERIFIED", "CLOSED") and not args.force:
        sys.stderr.write(
            "update_problem: %s status is '%s', not VERIFIED/CLOSED — refusing to "
            "archive (use --force to override)\n" % (args.pid, st or "(none)")
        )
        return 2

    moved = header + body.rstrip("\n") + "\n"
    del entries[idx]
    write(args.log, join_entries(preamble, entries))

    try:
        archive = read(args.archive)
    except OSError as e:
        sys.stderr.write(
            "update_problem: cannot read archive %s: %s\n" % (args.archive, e)
        )
        return 2
    if archive is None:
        archive = "# Problem Log Archive\n"
    if not archive.endswith("\n"):
        archive += "\n"
    write(args.archive, archive + "\n" + moved)
    print("archived %s -> %s" % (args.pid, args.archive))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="Safe writer for docs/problem_log.md.")
    ap.add_argument("--log", default=os.path.join("docs", "problem_log.md"))
    ap.add_argument("--archive", default=os.path.join("docs", "problem_log_archive.md"))
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("set-status", help="update an entry's first Status line")
    s.add_argument("pid")
    s.add_argument("status", help='new status, e.g. VERIFIED or "FIX SUBMITTED"')
    s.add_argument("--note", default="")
    s.add_argument("--date", default="")
    s.set_defaults(func=cmd_set_status)

    a = sub.add_parser("add", help="append a new OPEN problem")
    a.add_argument("title")
    a.add_argument("--priority", default="P2")
    a.add_argument("--severity", default="Medium")
    a.add_argument("--scene", default="TBD")
    a.add_argument("--root", default="TBD")
    a.add_argument("--symptom", default="TBD")
    a.add_argument("--fix", default="")
    a.add_argument("--date", default="")
    a.set_defaults(func=cmd_add)

    r = sub.add_parser("archive", help="move a VERIFIED/CLOSED entry to the archive")
    r.add_argument("pid")
    r.add_argument("--force", action="store_true")
    r.set_defaults(func=cmd_archive)

    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
