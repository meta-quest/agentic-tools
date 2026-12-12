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

"""list_problems.py — summarize docs/problem_log.md by status.

Canonical problem-log reader for interactive/agent use. It applies the same
status-classification and selection rule a compatible runner should use, so the
two never disagree. This preserves
build artifacts like problem logs:
  - entries split on a separator-tolerant header:  ^## P-NNN<anything>$
  - status = the FIRST WORD after **Status:**  (OPEN / RETEST / FIX / BLOCKED /
    VERIFIED / CLOSED / ...), uppercased
  - actionable iff that word is OPEN or RETEST
  - priority = **Priority:** P1|P2|P3  (default P3); actionable sort = P1>P2>P3,
    OPEN before RETEST, then ascending problem number

Usage:
    python3 "$HOME/.agents/skills/hz-unity-vr-game-bug-report/references/list_problems.py" [--status BUCKET] [--format FMT] [--log PATH]

  --status  actionable|open   OPEN + RETEST (the next-to-work set)
            fixed             FIX SUBMITTED (awaiting verification)
            blocked           BLOCKED (needs external/human action)
            verified|closed   VERIFIED / CLOSED
            outstanding       everything not verified/closed (default)
            all               every problem, grouped
  --format  table (default) | ids | json
  --log     path to the log (default: docs/problem_log.md under the cwd)

Exit code: 0 always (empty result is not an error); 2 on a missing log file.
"""

import argparse
import json
import os
import re
import sys

# Bucket keys in display order.
BUCKETS = ["actionable", "fixed", "blocked", "verified", "other"]
BUCKET_LABEL = {
    "actionable": "ACTIONABLE (OPEN / RETEST)",
    "fixed": "FIX SUBMITTED",
    "blocked": "BLOCKED",
    "verified": "VERIFIED / CLOSED",
    "other": "OTHER",
}
PRIO_RANK = {"P1": 0, "P2": 1, "P3": 2}
STATUS_RANK = {"OPEN": 0, "RETEST": 1}


def classify(status_word):
    """Map the first status word to a bucket (shared with compatible external runners)."""
    if status_word in ("OPEN", "RETEST"):
        return "actionable"
    if status_word == "FIX":  # "FIX SUBMITTED"
        return "fixed"
    if status_word == "BLOCKED":
        return "blocked"
    if status_word in ("VERIFIED", "CLOSED"):
        return "verified"
    return "other"


def parse(path):
    with open(path, encoding="utf-8") as fh:
        txt = fh.read()
    # Keep the full header line so we can recover the title; same P-NNN pattern
    # a compatible runner should use, just capturing the whole line instead of
    # only the id.
    parts = re.split(r"(?m)^(##\s+P-\d+\b.*)$", txt)
    out = []
    for i in range(1, len(parts), 2):
        header = parts[i].strip()
        body = parts[i + 1] if i + 1 < len(parts) else ""
        m = re.match(r"##\s+(P-\d+)", header)
        if not m:
            # Malformed header (e.g., "## P-abc") — skip gracefully rather than AttributeError.
            continue
        pid = m.group(1)
        # title = header minus "## P-NNN" and a leading separator (: — - space)
        title = re.sub(r"^##\s+P-\d+\s*[:\-—]?\s*", "", header).strip()
        # FIRST word after **Status:** — the same selection rule a compatible runner
        # should use, but tolerant of a bold-wrapped value
        # (`**Status:** **BLOCKED — …**`) so the status word is still recovered.
        sm = re.search(r"\*\*Status:\*\*\s*\**\s*([A-Za-z]+)", body)
        status_word = sm.group(1).upper() if sm else ""
        # full status line (first one) for display, minus any leading bold marker
        fm = re.search(r"(?m)^\s*-?\s*\*\*Status:\*\*\s*(.+)$", body)
        status_full = fm.group(1).strip().lstrip("*").strip() if fm else "(no status)"
        pm = re.search(r"\*\*Priority:\*\*\s*(P[123])", body)
        prio = pm.group(1) if pm else "P3"
        out.append(
            {
                "id": pid,
                "num": int(pid.split("-")[1]),
                "title": title,
                "status": status_word,
                "status_full": status_full,
                "priority": prio,
                "bucket": classify(status_word),
            }
        )
    return out


def sort_key(p):
    if p["bucket"] == "actionable":
        return (
            PRIO_RANK.get(p["priority"], 2),
            STATUS_RANK.get(p["status"], 9),
            p["num"],
        )
    return (0, 0, p["num"])


def select(problems, status):
    if status in ("all",):
        return list(problems)
    if status in ("actionable", "open"):
        want = {"actionable"}
    elif status in ("fixed", "fix-submitted"):
        want = {"fixed"}
    elif status == "blocked":
        want = {"blocked"}
    elif status in ("verified", "closed"):
        want = {"verified"}
    else:  # outstanding (default)
        want = {"actionable", "fixed", "blocked", "other"}
    return [p for p in problems if p["bucket"] in want]


def main(argv=None):
    ap = argparse.ArgumentParser(
        add_help=True, description="Summarize docs/problem_log.md by status."
    )
    ap.add_argument(
        "--status",
        default="outstanding",
        help="actionable|open, fixed, blocked, verified|closed, outstanding (default), all",
    )
    ap.add_argument("--format", default="table", choices=["table", "ids", "json"])
    ap.add_argument(
        "--log",
        default=os.path.join("docs", "problem_log.md"),
        help="path to problem_log.md (default: docs/problem_log.md)",
    )
    args = ap.parse_args(argv)

    if not os.path.isfile(args.log):
        sys.stderr.write("list_problems: log not found: %s\n" % args.log)
        return 2

    problems = parse(args.log)
    chosen = select(problems, args.status.lower())

    if args.format == "ids":
        for p in sorted(chosen, key=lambda x: x["num"]):
            print(p["id"])
        return 0

    if args.format == "json":
        for p in chosen:
            p.pop("num", None)
        print(json.dumps(sorted(chosen, key=lambda x: x["id"]), indent=2))
        return 0

    # table
    total = len(problems)
    n_out = sum(1 for p in problems if p["bucket"] != "verified")
    n_ver = total - n_out
    print(
        "Problems in %s — %d total (%d outstanding, %d verified/closed)"
        % (args.log, total, n_out, n_ver)
    )
    shown = 0
    for b in BUCKETS:
        rows = sorted([p for p in chosen if p["bucket"] == b], key=sort_key)
        if not rows:
            continue
        print("\n%s (%d)" % (BUCKET_LABEL[b], len(rows)))
        for p in rows:
            tag = ("[%s] " % p["priority"]) if b == "actionable" else ""
            title = p["title"] if len(p["title"]) <= 88 else p["title"][:87] + "…"
            print("  %-7s %s%s" % (p["id"], tag, title))
            shown += 1
    if shown == 0:
        print("\n(no problems match --status %s)" % args.status)
    return 0


if __name__ == "__main__":
    sys.exit(main())
