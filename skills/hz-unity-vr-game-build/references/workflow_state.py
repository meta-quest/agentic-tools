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

"""Selected-task LOCAL ledger operations, NOT authenticated verification.

Usage (all FILE paths must be inside PROJECT):
  python3 workflow_state.py task --project PROJECT --task-id T-001
  python3 workflow_state.py enrich --project PROJECT --task-id T-001 --updates FILE
  python3 workflow_state.py complete --project PROJECT --task-id T-001 \
      --expected-sha256 HASH --evidence FILE

`task` returns the exact canonical task SHA256, verification_expectations, and
same-phase queue counts/IDs (200 per page; --offset pages inventory). Task JSON
is bounded to 64 KiB. Nothing selects another task or allocates/renames IDs.
`enrich` accepts only task/verify/design_intent/build_ready. Existing verify text
must remain verbatim, and existing design_intent cannot be replaced. No-op
updates do not rewrite files or log. Re-read task after enrichment.

Evidence JSON: {"task_id":"T-001", "visual_required":false, "checks":[
  {"expectation":"EXACT expectation from task output", "status":"pass",
   "kind":"logic", "artifacts":["Logs/check.txt"]}]}
Every verify clause (split ONLY on semicolons/newlines) needs exactly one pass
record. Kinds: logic, structural, visual, input, visual_input (both gates).
No unknown fields or waivers.
Visual/spatial/XRSIM wording, spatial/interaction/feedback stages, or the caller's
visual_required flag require a visual check with a nonempty >15 KiB PNG under
Screenshots/TASK-ID_*.png. Input wording/interaction stage also require an input
check. These are conservative minimums, NOT a complete prose/gate interpreter.
The caller must actually perform ALL skill gates, input tests, screenshot review,
regressions and lifecycle checks; local files/claims can be fabricated or stale.

Completion sets passes from caller claims, archives the unchanged enriched task,
appends a LOCAL activity record and a GDD evidence INDEX (never criterion `met`).
Required existing files: build_tasks.md/completed_build_tasks.md (bare arrays),
game_design_spec.md (selected phase's Verification evidence heading), activity.md.
Unrelated array entries and Markdown remain byte-for-byte unchanged.

Uses unity_operation.py's .agent-operations/lock; ship that sibling resource too.
Retain .agent-operations/workflow-pending.json after interruption: repeat the
EXACT complete request to replay. Changed file/artifact hashes refuse recovery
before any write; never delete a pending journal to force completion. Retained
workflow-complete-TASK-ID.json receipts make repeats no-ops. Other commands
refuse pending journals. Multi-file writes are recoverable, not globally atomic
for readers ignoring the lock. Noncooperating writers must be stopped: hashes
catch observed conflicts, but a filesystem replace is not an external-writer CAS.
No scans, editor calls, builds, VCS, proof of gameplay, or verification caching.
"""

from __future__ import annotations

import argparse
import copy
import functools
import hashlib
import importlib.util
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

FILES = (
    "build_tasks.md",
    "completed_build_tasks.md",
    "game_design_spec.md",
    "activity.md",
)
LIMIT = 8 * 1024 * 1024
PENDING = ".agent-operations/workflow-pending.json"
LOCAL = "local caller-reported; NOT authenticated verification or gameplay proof"
VISUAL = re.compile(
    r"\b(xrsim|spatial|visual|screenshot|render\w*|visib\w*|position\w*|rotation|"
    r"scale|orientation|placement|layout|material\w*|shader\w*|texture\w*|ui|"
    r"overlap|z-fighting|floor|wall|locomotion)\b",
    re.I,
)
INPUT = re.compile(
    r"\b(input|interaction\w*|grab\w*|pinch\w*|poke\w*|grip|teleport\w*|"
    r"locomotion|openxr_set_controller_input|openxr_set_head_pose)\b",
    re.I,
)


class StateError(ValueError):
    pass


@functools.lru_cache(maxsize=1)
def operations():
    spec = importlib.util.spec_from_file_location(
        "workflow_unity_operation", Path(__file__).with_name("unity_operation.py")
    )
    if spec is None or spec.loader is None:
        raise StateError("unity_operation.py sibling resource is required")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=True
    ).encode()


def task_hash(task):
    return sha(canonical(task))


def unique_object(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise StateError("duplicate JSON object key")
        value[key] = item
    return value


def reject_constant(value):
    raise StateError("nonfinite JSON number: " + value)


def decode(text):
    return json.loads(
        text, object_pairs_hook=unique_object, parse_constant=reject_constant
    )


def safe_path(project, value):
    if (
        not isinstance(value, (str, Path))
        or not str(value)
        or any(ord(char) < 32 or char in "\u007f\u2028\u2029" for char in str(value))
    ):
        raise StateError("nonempty file path without control characters required")
    path = Path(value)
    if ".." in path.parts:
        raise StateError("path traversal is not allowed")
    path = path if path.is_absolute() else project / path
    try:
        relative = path.relative_to(project)
    except ValueError as exc:
        raise StateError("all file paths must be inside project") from exc
    current = project
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            raise StateError("symlink paths are not allowed")
    return path


def read_bytes(project, name, limit=LIMIT, optional=False):
    path = safe_path(project, name)
    if optional and not path.exists():
        return None
    if not path.is_file():
        raise StateError("required regular file missing: " + str(name))
    with path.open("rb") as stream:
        raw = stream.read(limit + 1)
    if len(raw) > limit:
        raise StateError("file exceeds bounded read limit: " + str(name))
    return raw


def current_hash(project, name):
    raw = read_bytes(project, name, limit=8 * LIMIT, optional=True)
    return None if raw is None else sha(raw)


class TaskArray:
    """Parse a bare array, retaining exact spans of unrelated entries."""

    def __init__(self, raw):
        self.text = raw.decode("utf-8")
        self.rows = decode(self.text)
        if not isinstance(self.rows, list):
            raise StateError("task files must be bare JSON arrays")
        self.spans = []
        decoder = json.JSONDecoder(
            object_pairs_hook=unique_object, parse_constant=reject_constant
        )
        pos = self.text.index("[") + 1
        for row in self.rows:
            pos = self.skip_space(pos)
            _, end = decoder.raw_decode(self.text, pos)
            self.spans.append((pos, end))
            pos = self.skip_space(end)
            if self.text[pos] == ",":
                pos += 1
            self.validate_row(row)
        self.close = self.text.rindex("]")
        ids = [row["id"] for row in self.rows]
        if len(ids) != len(set(ids)):
            raise StateError("duplicate task IDs")

    def skip_space(self, pos):
        while self.text[pos].isspace():
            pos += 1
        return pos

    @staticmethod
    def validate_row(row):
        if not isinstance(row, dict) or not all(
            isinstance(row.get(key), str) and row[key].strip()
            for key in ("id", "phase", "stage", "task", "verify")
        ):
            raise StateError("invalid task object or missing required fields")
        if not re.fullmatch(r"T-\d{3,20}|TP-\d{3,20}[A-Z]{1,8}", row["id"]):
            raise StateError("invalid existing task ID")
        if row["phase"] not in ("prototype", "slice", "scale", "publish"):
            raise StateError("invalid task phase")
        if type(row.get("passes")) is not bool:
            raise StateError("task passes must be boolean")

    def replace(self, index, task):
        start, end = self.spans[index]
        return (
            self.text[:start]
            + json.dumps(task, indent=2, ensure_ascii=True)
            + self.text[end:]
        )

    def remove(self, index):
        start, end = self.spans[index]
        if index + 1 < len(self.spans):
            end = self.spans[index + 1][0]
        elif index:
            start = self.spans[index - 1][1]
        return self.text[:start] + self.text[end:]

    def append(self, task):
        prefix = self.text[: self.close]
        return (
            prefix
            + ("," if self.rows else "")
            + "\n"
            + json.dumps(task, indent=2)
            + "\n"
            + self.text[self.close :]
        )


def queues(project):
    raw = {name: read_bytes(project, name) for name in FILES[:2]}
    active, completed = (TaskArray(raw[name]) for name in FILES[:2])
    if any(row["passes"] is not False for row in active.rows) or any(
        row["passes"] is not True for row in completed.rows
    ):
        raise StateError("active/completed arrays have inconsistent passes flags")
    if {row["id"] for row in active.rows} & {row["id"] for row in completed.rows}:
        raise StateError("task ID exists in both arrays")
    return raw, active, completed


def selected(active, task_id):
    for index, row in enumerate(active.rows):
        if row["id"] == task_id:
            return index, row
    raise StateError("selected existing active task not found")


def expectations(task):
    return [
        part.strip() for part in re.split(r"[;\n]+", task["verify"]) if part.strip()
    ]


def pending_refusal(project):
    if safe_path(project, PENDING).exists():
        raise StateError("pending completion: repeat its exact complete request first")


def task_read(project, task_id, offset):
    pending_refusal(project)
    _, active, completed = queues(project)
    _, task = selected(active, task_id)
    if len(canonical(task)) > 65536:
        raise StateError("selected task exceeds 64 KiB output limit")
    phase_active = [row for row in active.rows if row["phase"] == task["phase"]]
    phase_done = [row for row in completed.rows if row["phase"] == task["phase"]]
    inventory = [("active", row["id"]) for row in phase_active] + [
        ("completed", row["id"]) for row in phase_done
    ]
    return {
        "task": task,
        "sha256": task_hash(task),
        "verification_expectations": expectations(task),
        "queue": {
            "phase": task["phase"],
            "active_count": len(phase_active),
            "completed_count": len(phase_done),
            "blocked_count": sum("blocked" in row for row in phase_active),
            "inventory": inventory[offset : offset + 200],
            "offset": offset,
            "next_offset": offset + 200 if offset + 200 < len(inventory) else None,
        },
    }


def atomic_replace(project, name, raw, expected):
    path = safe_path(project, name)
    fd, temp = tempfile.mkstemp(dir=path.parent, prefix=".workflow-")
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        if current_hash(project, name) != expected:
            raise StateError("concurrent file modification: " + name)
        safe_path(project, name)
        os.replace(temp, path)
        operations().sync_directory(path.parent)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def enrich(project, task_id, updates_file):
    pending_refusal(project)
    raw, active, _ = queues(project)
    updates_raw = read_bytes(project, updates_file, 65536)
    updates = decode(updates_raw)
    if not isinstance(updates, dict) or set(updates) - {
        "task",
        "verify",
        "design_intent",
        "build_ready",
    }:
        raise StateError("only task/verify/design_intent/build_ready updates allowed")
    index, task = selected(active, task_id)
    for key, value in updates.items():
        if key == "build_ready":
            if type(value) is not bool:
                raise StateError("build_ready must be boolean")
        elif not isinstance(value, str) or not value.strip():
            raise StateError("updated text must be nonempty")
    if "verify" in updates and (
        task["verify"] not in updates["verify"]
        or re.findall(r"\bSC-\d+\b", task["verify"])
        != re.findall(r"\bSC-\d+\b", updates["verify"])
    ):
        raise StateError(
            "preserve original verification text and all criterion references"
        )
    if (
        "design_intent" in task
        and updates.get("design_intent", task["design_intent"]) != task["design_intent"]
    ):
        raise StateError("existing design_intent is immutable")
    updated = {**task, **updates}
    if len(canonical(updated)) > 65536:
        raise StateError("enriched task exceeds 64 KiB output limit")
    if updated == task:
        return {"changed": False, "task_id": task_id, "sha256": task_hash(task)}
    for name, content in {**raw, str(updates_file): updates_raw}.items():
        if current_hash(project, name) != sha(content):
            raise StateError("concurrent file modification: " + name)
    atomic_replace(
        project, FILES[0], active.replace(index, updated).encode(), sha(raw[FILES[0]])
    )
    return {"changed": True, "task_id": task_id, "sha256": task_hash(updated)}


def artifact_guards(project, task, evidence_file, artifacts):
    guards, has_screenshot = {}, False
    for artifact in artifacts:
        if not isinstance(artifact, str):
            raise StateError("artifact paths must be strings")
        path = safe_path(project, artifact)
        name = str(path.relative_to(project))
        if (
            name in FILES
            or path.is_relative_to(project / ".agent-operations")
            or path == safe_path(project, evidence_file)
        ):
            raise StateError(
                "ledger files and evidence manifest are not verification artifacts"
            )
        content = read_bytes(project, name)
        if not content:
            raise StateError("empty evidence artifact")
        guards[name] = sha(content)
        has_screenshot |= (
            path.parent == project / "Screenshots"
            and path.name.startswith(task["id"] + "_")
            and path.suffix.lower() == ".png"
            and content.startswith(b"\x89PNG\r\n\x1a\n")
            and len(content) > 15 * 1024
        )
    return guards, has_screenshot


def passing_check(check):
    if not isinstance(check, dict) or set(check) != {
        "expectation",
        "status",
        "kind",
        "artifacts",
    }:
        raise StateError("invalid check record; unknown evidence/waivers refused")
    if check["status"] != "pass" or check["kind"] not in (
        "logic",
        "structural",
        "visual",
        "input",
        "visual_input",
    ):
        raise StateError("every check must explicitly pass with a supported kind")
    if (
        not isinstance(check["expectation"], str)
        or not isinstance(check["artifacts"], list)
        or not check["artifacts"]
    ):
        raise StateError("check expectation and existing local artifacts required")
    kinds = {"visual", "input"} if check["kind"] == "visual_input" else {check["kind"]}
    if INPUT.search(check["expectation"]) and "input" not in kinds:
        raise StateError("input expectation requires an input or visual_input record")
    if VISUAL.search(check["expectation"]) and "visual" not in kinds:
        raise StateError("visual expectation requires a visual or visual_input record")
    return kinds


def evidence_record(project, task, evidence_file, evidence_raw=None):
    # Validate and guard the same bytes the caller hashed into its request.
    if evidence_raw is None:
        evidence_raw = read_bytes(project, evidence_file, 128 * 1024)
    evidence = decode(evidence_raw)
    if not isinstance(evidence, dict) or set(evidence) != {
        "task_id",
        "visual_required",
        "checks",
    }:
        raise StateError(
            "evidence requires task_id, visual_required, checks; no waivers"
        )
    if (
        evidence["task_id"] != task["id"]
        or type(evidence["visual_required"]) is not bool
    ):
        raise StateError("evidence task/visual requirement mismatch")
    checks = evidence["checks"]
    if not isinstance(checks, list) or not checks:
        raise StateError("complete explicit passing check records are required")
    guards = {
        str(safe_path(project, evidence_file).relative_to(project)): sha(evidence_raw)
    }
    seen, kinds = [], set()
    for check in checks:
        check_kinds = passing_check(check)
        artifacts, has_screenshot = artifact_guards(
            project, task, evidence_file, check["artifacts"]
        )
        if "visual" in check_kinds and not has_screenshot:
            raise StateError(
                "visual checks require Screenshots/TASK-ID_*.png (>15 KiB)"
            )
        guards.update(artifacts)
        seen.append(check["expectation"])
        kinds.update(check_kinds)
    required = expectations(task)
    if len(seen) != len(set(seen)) or set(seen) != set(required):
        raise StateError("checks must cover every exact verification expectation once")
    text = task["verify"] + " " + task["task"]
    visual = (
        evidence["visual_required"]
        or VISUAL.search(text)
        or task["stage"] in ("space", "interaction", "feedback")
    )
    inputs = INPUT.search(text) or task["stage"] == "interaction"
    if visual and "visual" not in kinds:
        raise StateError(
            "visual/spatial/XRSIM task requires screenshot check; no waiver"
        )
    if inputs and "input" not in kinds:
        raise StateError("input expectation requires an explicit passing input record")
    return evidence, guards


def append_gdd(raw, task, evidence_name):
    text = raw.decode("utf-8")
    phases = list(re.finditer(r"^## Phase: ([^\r\n]+)\r?$", text, re.M))
    matching = [i for i, match in enumerate(phases) if match[1] == task["phase"]]
    if len(matching) != 1:
        raise StateError("GDD must contain exactly one selected phase section")
    i = matching[0]
    start, end = (
        phases[i].end(),
        (phases[i + 1].start() if i + 1 < len(phases) else len(text)),
    )
    headings = list(re.finditer(r"^### ([^\r\n]+)\r?$", text[start:end], re.M))
    verification = [
        i for i, match in enumerate(headings) if match[1] == "Verification evidence"
    ]
    if len(verification) != 1:
        raise StateError(
            "GDD selected phase requires one Verification evidence heading"
        )
    i = verification[0]
    insert = start + headings[i + 1].start() if i + 1 < len(headings) else end
    criteria = list(dict.fromkeys(re.findall(r"\bSC-\d+\b", task["verify"])))
    newline = "\r\n" if "\r\n" in text else "\n"
    refs = criteria or ["unmapped (build-owned)"]
    lines = [
        f"- {ref} — implementation verified — {task['id']} — {evidence_name} ({LOCAL})"
        for ref in refs
    ]
    addition = (
        ("" if text[:insert].endswith("\n") else newline)
        + newline.join(lines)
        + newline
    )
    return (text[:insert] + addition + text[insert:]).encode("utf-8")


def receipt_name(task_id):
    return ".agent-operations/workflow-complete-" + task_id + ".json"


def check_snapshot(project, expected):
    for name, wanted in expected.items():
        if current_hash(project, name) != wanted:
            raise StateError("concurrent file/artifact modification: " + name)


def journal_payload(journal, request):  # noqa: C901
    if not isinstance(journal, dict) or set(journal) != {
        "task_id",
        "request",
        "guards",
        "writes",
        "result",
    }:
        raise StateError("invalid completion journal")
    task_id = journal["task_id"]
    if not isinstance(task_id, str) or not re.fullmatch(
        r"T-\d{3,20}|TP-\d{3,20}[A-Z]{1,8}", task_id
    ):
        raise StateError("invalid journal task ID")
    if journal["request"] != request:
        raise StateError("pending journal belongs to a different complete request")
    writes, guards = journal["writes"], journal["guards"]
    names = [*FILES, receipt_name(task_id)]
    if not isinstance(writes, list) or not all(
        isinstance(item, dict) for item in writes
    ):
        raise StateError("invalid journal writes")
    if [item.get("path") for item in writes] != names or not isinstance(guards, dict):
        raise StateError("invalid journal target paths/guards")
    if set(guards) & {*names, PENDING} or not all(
        isinstance(name, str)
        and isinstance(value, str)
        and re.fullmatch(r"[0-9a-f]{64}", value)
        for name, value in guards.items()
    ):
        raise StateError("invalid journal artifact guards")
    for item in writes:
        if set(item) != {
            "path",
            "before_sha256",
            "after_sha256",
            "after",
        } or not isinstance(item["after"], str):
            raise StateError("invalid journal write record")
        if (
            len(item["after"].encode()) > LIMIT
            or sha(item["after"].encode()) != item["after_sha256"]
        ):
            raise StateError("invalid journal payload hash/size")
        before = item["before_sha256"]
        if (
            before is None
            and item["path"] != names[-1]
            or before is not None
            and (
                not isinstance(before, str) or not re.fullmatch(r"[0-9a-f]{64}", before)
            )
        ):
            raise StateError("invalid journal before hash")
    active, done = (TaskArray(item["after"].encode()) for item in writes[:2])
    archived = [row for row in done.rows if row["id"] == task_id]
    if (
        len(archived) != 1
        or archived[0]["passes"] is not True
        or any(row["id"] == task_id for row in active.rows)
    ):
        raise StateError("invalid journal task move")
    append_gdd(writes[2]["after"].encode(), archived[0], "local-journal-validation")
    receipt = decode(writes[4]["after"])
    if (
        not isinstance(receipt, dict)
        or receipt.get("task_after_sha256") != task_hash(archived[0])
        or receipt.get("request") != request
    ):
        raise StateError("invalid journal receipt")
    return writes, guards


def replay(project, journal_raw, request):
    journal = decode(journal_raw)
    writes, guards = journal_payload(journal, request)
    snapshot = {PENDING: sha(journal_raw), **guards}
    for item in writes:
        found = current_hash(project, item["path"])
        if found not in (item.get("before_sha256"), item["after_sha256"]):
            raise StateError(
                "journal conflict; external modifications will not be overwritten"
            )
        snapshot[item["path"]] = found
    check_snapshot(project, snapshot)
    for item in writes:
        check_snapshot(project, snapshot)
        if snapshot[item["path"]] != item["after_sha256"]:
            atomic_replace(
                project, item["path"], item["after"].encode(), snapshot[item["path"]]
            )
            snapshot[item["path"]] = item["after_sha256"]
    check_snapshot(project, snapshot)
    safe_path(project, PENDING).unlink()
    operations().sync_directory(project / ".agent-operations")
    return journal["result"]


def complete(project, task_id, expected, evidence_file):
    if not re.fullmatch(r"[0-9a-f]{64}", expected):
        raise StateError("exact task SHA256 from prior task read is required")
    evidence_name = str(safe_path(project, evidence_file).relative_to(project))
    evidence_raw = read_bytes(project, evidence_name, 128 * 1024)
    request = task_hash(
        {
            "task_id": task_id,
            "expected": expected,
            "evidence_path": evidence_name,
            "evidence": decode(evidence_raw),
        }
    )
    journal_raw = read_bytes(project, PENDING, 8 * LIMIT, optional=True)
    if journal_raw is not None:
        return replay(project, journal_raw, request)
    raw, active, completed = queues(project)
    raw.update({name: read_bytes(project, name) for name in FILES[2:]})
    receipt_path = receipt_name(task_id)
    previous = read_bytes(project, receipt_path, optional=True)
    if previous is not None:
        receipt = decode(previous)
        archived = [row for row in completed.rows if row["id"] == task_id]
        if (
            not isinstance(receipt, dict)
            or set(receipt) != {"request", "task_after_sha256", "guards", "result"}
            or not isinstance(receipt["guards"], dict)
            or not isinstance(receipt["result"], dict)
            or receipt.get("request") != request
            or len(archived) != 1
            or task_hash(archived[0]) != receipt.get("task_after_sha256")
        ):
            raise StateError("completion receipt/request/archive mismatch")
        check_snapshot(project, receipt["guards"])
        return {**receipt["result"], "changed": False}
    index, task = selected(active, task_id)
    if task_hash(task) != expected:
        raise StateError(
            "stale selected-task SHA256; re-read and verify the current task"
        )
    if "blocked" in task or task.get("build_ready") is not True:
        raise StateError("blocked or unenriched task cannot complete")
    _, guards = evidence_record(project, task, evidence_name, evidence_raw)
    archived = copy.deepcopy(task)
    archived["passes"] = True
    stamp = datetime.now(timezone.utc).isoformat()
    activity = raw[FILES[3]].decode("utf-8")
    newline = "\r\n" if "\r\n" in activity else "\n"
    entry = (
        f"- {stamp} — {task_id} — LOCAL completion — {evidence_name} — {LOCAL}{newline}"
    )
    if not any(
        row["phase"] == task["phase"] and row["id"] != task_id for row in active.rows
    ):
        entry += f"- {stamp} — PHASE COMPLETE: {task['phase']} — local queue exhausted; not gameplay proof{newline}"
    result = {
        "changed": True,
        "task_id": task_id,
        "ledger_status": "completed",
        "verification": LOCAL,
    }
    receipt = {
        "request": request,
        "task_after_sha256": task_hash(archived),
        "guards": guards,
        "result": result,
    }
    outputs = [
        active.remove(index).encode(),
        completed.append(archived).encode(),
        append_gdd(raw[FILES[2]], task, evidence_name),
        (
            activity
            + ("" if not activity or activity.endswith("\n") else newline)
            + entry
        ).encode(),
        canonical(receipt) + b"\n",
    ]
    writes = [
        {
            "path": name,
            "before_sha256": sha(raw[name]) if name in raw else None,
            "after_sha256": sha(content),
            "after": content.decode("utf-8"),
        }
        for name, content in zip([*FILES, receipt_path], outputs)
    ]
    journal = {
        "task_id": task_id,
        "request": request,
        "guards": guards,
        "writes": writes,
        "result": result,
    }
    journal_payload(journal, request)
    check_snapshot(
        project, {**guards, **{item["path"]: item["before_sha256"] for item in writes}}
    )
    journal_raw = canonical(journal) + b"\n"
    if len(journal_raw) > 8 * LIMIT:
        raise StateError("completion journal exceeds 64 MiB limit")
    atomic_replace(project, PENDING, journal_raw, None)
    return replay(project, read_bytes(project, PENDING, 8 * LIMIT), request)


def run(
    command,
    project,
    task_id,
    *,
    updates=None,
    expected_sha256=None,
    evidence=None,
    offset=0,
):
    project = Path(project).resolve()
    if not project.is_dir() or not re.fullmatch(
        r"T-\d{3,20}|TP-\d{3,20}[A-Z]{1,8}", task_id
    ):
        raise StateError(
            "existing project directory and existing safe task ID required"
        )
    if type(offset) is not int or offset < 0:
        raise StateError("inventory offset must be nonnegative")
    directory = safe_path(project, ".agent-operations")
    directory.mkdir(exist_ok=True)
    safe_path(project, ".agent-operations/lock")
    with operations().ProjectLock(directory):
        if (
            command == "complete"
            and safe_path(project, ".agent-operations/active.json").exists()
        ):
            raise StateError(
                "Editor operation unresolved; completion cannot establish project readiness"
            )
        if command == "task":
            return task_read(project, task_id, offset)
        if command == "enrich":
            return enrich(project, task_id, updates)
        if command == "complete":
            return complete(project, task_id, expected_sha256, evidence)
        raise StateError("unknown workflow command")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)
    for command in ("task", "enrich", "complete"):
        sub = subparsers.add_parser(command)
        sub.add_argument("--project", required=True)
        sub.add_argument("--task-id", required=True)
        if command == "task":
            sub.add_argument("--offset", type=int, default=0)
        elif command == "enrich":
            sub.add_argument("--updates", required=True)
        else:
            sub.add_argument("--expected-sha256", required=True)
            sub.add_argument("--evidence", required=True)
    args = parser.parse_args(argv)
    try:
        result = run(
            args.command,
            args.project,
            args.task_id,
            updates=getattr(args, "updates", None),
            expected_sha256=getattr(args, "expected_sha256", None),
            evidence=getattr(args, "evidence", None),
            offset=getattr(args, "offset", 0),
        )
    except (OSError, ValueError) as exc:
        print(json.dumps({"ledger_status": "refused", "reason": str(exc)}))
        return 1
    print(json.dumps(result, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
