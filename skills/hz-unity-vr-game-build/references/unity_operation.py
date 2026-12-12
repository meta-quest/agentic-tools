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

"""Bounded, at-most-once Unity operations via the authenticated official CLI.

    python unity_operation.py compile --project-path PROJECT --operation-id ID
    python unity_operation.py test --project-path PROJECT --operation-id ID \
        --params '{"mode":"EditMode"}'
    python unity_operation.py build --project-path PROJECT --operation-id ID \
        --params '{"target":"Android","outputPath":"PROJECT/Build/game.apk",\
"scenes":["Assets/Scenes/Game.unity"],"confirm":true}' --deadline 600

Repeat the SAME invocation to observe/resume, never to dispatch again. State is
kept in PROJECT/.agent-operations (do not delete unresolved records). Exit codes:
0 success, 1 failure, 2 pending/unknown. Deadlines bound each invocation, not the
Editor's operation. Only the helper's CLI child is killed; never the Editor.

Current grouped routes are checked against the runtime CLI catalog before
submission. Legacy v0.3 aliases are NOT tried.

No job wait route for test --detach was verified. Tests therefore use the
supported synchronous `test run`, accepting only its direct result. After a
lost response, `test status` is observation only, NOT proof a retained result
belongs to this request. An optional --contract JSON file can provide explicit
start_id_path/status_id_path for these SAME supported start/status routes when
a caller has verified a correlated response schema; there are no guessed job
APIs, and a missing/mismatched ID always fails closed.
"""

from __future__ import annotations

import argparse
import errno
import hashlib
import json
import math
import ntpath
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path


class ContractError(ValueError):
    pass


class ApplicationError(RuntimeError):
    pass


class EvidenceError(RuntimeError):
    """A completed operation has genuine failing/nonpassing evidence."""


class Budget:
    def __init__(
        self, seconds=90, read_timeout=10, clock=time.monotonic, sleep=time.sleep
    ):
        if not all(math.isfinite(v) and v > 0 for v in (seconds, read_timeout)):
            raise ContractError("deadline and read timeout must be finite and positive")
        self.clock, self.sleep = clock, sleep
        self.end = clock() + seconds
        self.read_timeout = read_timeout

    def remaining(self):
        return max(0.0, self.end - self.clock())

    def check(self):
        if self.remaining() <= 0:
            raise TimeoutError("caller deadline exhausted")

    def pause(self, seconds):
        self.check()
        self.sleep(min(seconds, self.remaining()))


CLI_JSON_MAX_BYTES: int = 8 * 1024 * 1024


def unity_executable(windows=None):
    if windows is None:
        windows = os.name == "nt"
    if not windows:
        return shutil.which("unity") or "unity"
    launcher = (
        shutil.which("unity.cmd") or shutil.which("unity.bat") or shutil.which("unity")
    )
    if not launcher:
        raise FileNotFoundError("Unity CLI executable is not on PATH")
    if ntpath.splitext(launcher)[1].lower() == ".exe":
        return launcher
    if ntpath.splitext(launcher)[1].lower() not in (".cmd", ".bat"):
        raise ContractError(
            "Windows Unity launcher is not a native executable or supported shim"
        )
    with open(launcher, encoding="utf-8-sig") as stream:
        raw = stream.read(8193)
    if len(raw) > 8192:
        raise ContractError("Unity shim exceeds the 8 KiB limit")
    lines = [line.strip() for line in raw.splitlines() if line.strip()]
    if lines and lines[0].lower() in ("@echo off", "echo off"):
        lines.pop(0)
    match = (
        re.fullmatch(r'@?"([^"\r\n]+)"\s+%\*', lines[0]) if len(lines) == 1 else None
    )
    if match is None:
        raise ContractError(
            "Unity shim is not a single literal native executable forwarding argv"
        )
    native = match[1]
    if native.lower().startswith("%~dp0"):
        native = ntpath.join(ntpath.dirname(launcher), native[len("%~dp0") :])
    if "%" in native or not ntpath.isabs(native):
        raise ContractError(
            "Unity shim native path contains unsupported expansion or is not absolute"
        )
    if ntpath.basename(native).lower() not in (
        "unity.exe",
        "unitycli.exe",
        "unity-windows-x64.exe",
    ) or not os.path.isfile(native):
        raise ContractError("Unity shim native CLI target is missing or unsupported")
    return native


class CLITransport:
    """Fixed executable/argv, no shell, bounded process wait AND kill/reap."""

    def __init__(self, project):
        self.project = str(project)

    def _run(self, args, budget):
        budget.check()
        # Reserve cleanup time inside the caller's total deadline.
        cleanup = min(1.0, budget.remaining() / 4)
        timeout = min(budget.read_timeout, budget.remaining() - cleanup)
        flags = {"start_new_session": True} if os.name != "nt" else {}
        with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
            proc = subprocess.Popen(
                [
                    unity_executable(),
                    "--proxy-disable",
                    "--format",
                    "json",
                    "--no-banner",
                    "--no-pager",
                    "--non-interactive",
                    *args,
                ],
                stdout=out,
                stderr=err,
                stdin=subprocess.DEVNULL,
                shell=False,
                **flags,
            )
            try:
                proc.wait(timeout=timeout)
            except (subprocess.TimeoutExpired, KeyboardInterrupt):
                self._kill(proc)
                try:
                    proc.wait(timeout=min(cleanup, budget.remaining()))
                except subprocess.TimeoutExpired as exc:
                    raise TimeoutError(
                        "CLI killed but reap deadline exhausted"
                    ) from exc
                raise TimeoutError("CLI timed out; Editor outcome is unknown") from None
            out.seek(0)
            raw = out.read(CLI_JSON_MAX_BYTES + 1)
            if len(raw) > CLI_JSON_MAX_BYTES:
                raise ContractError("CLI JSON exceeds 8 MiB limit")
            err.seek(0)
            diagnostic = safe_cli_diagnostic(
                err.read(CLI_JSON_MAX_BYTES + 1).decode("utf-8", "replace")
            )
            suffix = (
                ": " + diagnostic
                if diagnostic
                else "; unrecognized diagnostic withheld"
            )
            budget.check()
            try:
                response = json.loads(raw)
            except ValueError as exc:
                raise ContractError(
                    "CLI did not return one complete JSON object" + suffix
                ) from exc
            check_application(response)
            if response.get("success") is not True:
                raise ContractError("CLI success envelope missing or changed")
            if proc.returncode:
                raise ApplicationError("CLI exited unsuccessfully" + suffix)
            return response

    @staticmethod
    def _kill(proc):
        if os.name == "nt":
            proc.kill()
        else:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass

    def catalog(self, budget):
        response = self._run(["list", "--project-path", self.project], budget)
        check_application(response)
        data = response.get("data")
        tools = data.get("tools") if isinstance(data, dict) else None
        if not isinstance(tools, list):
            raise ContractError("unity list changed: expected data.tools array")
        return tools

    def call(self, command, params, budget):
        args = ["command", "--project-path", self.project, *command.split()]
        for name, value in params.items():
            if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", name):
                raise ContractError("invalid parameter name")
            text = value if isinstance(value, str) else json.dumps(value)
            # Never let a value become another CLI flag.
            if text.startswith("-") or "\x00" in text:
                raise ContractError("flag-like or NUL-containing parameter value")
            args.extend(["--" + name, text])
        response = self._run(args, budget)
        check_application(response)
        data = response.get("data")
        if not isinstance(data, dict) or data.get("command") != command:
            raise ContractError("CLI response command/envelope changed")
        result = data.get("result")
        if not isinstance(result, dict):
            raise ContractError(
                "CLI result is not an object (detached jobs unsupported)"
            )
        check_application(result)
        return result


_DIAGNOSTIC_MESSAGES: dict[str, str] = {
    "EDITOR_NOT_READY": "Editor is not ready",
    "PROJECT_NOT_FOUND": "Project not found",
    "CONNECTION_REFUSED": "Connection refused",
    "COMPILATION_FAILED": "Compilation failed",
    "REQUEST_TIMEOUT": "Request timed out",
    "UNKNOWN_COMMAND": "Unknown command",
    "INVALID_PARAMETERS": "Invalid parameters",
    "SCENE_UNSAVED": "Scene has unsaved changes",
}


def safe_cli_diagnostic(value):
    """Return only recognized codes/whole messages, never foreign identifiers."""
    if isinstance(value, dict):
        code = value.get("code")
        if isinstance(code, str) and code in _DIAGNOSTIC_MESSAGES:
            return code + ": " + _DIAGNOSTIC_MESSAGES[code]
        return safe_cli_diagnostic(value.get("message"))
    if isinstance(value, list):
        causes = [safe_cli_diagnostic(item) for item in value[:8]]
        return "; ".join(cause for cause in causes if cause)
    if not isinstance(value, str) or len(value) > CLI_JSON_MAX_BYTES:
        return ""
    for line in value.splitlines():
        message = line.strip().removeprefix("error: ").rstrip(".")
        for code, known in _DIAGNOSTIC_MESSAGES.items():
            if message.casefold() == known.casefold() or message == code:
                return code + ": " + known
    return ""


_SAFE_REASONS: frozenset[str] = frozenset(
    {
        "CLI JSON exceeds 8 MiB limit",
        "CLI killed but reap deadline exhausted",
        "CLI response command/envelope changed",
        "CLI result is not an object (detached jobs unsupported)",
        "CLI success envelope missing or changed",
        "CLI timed out; Editor outcome is unknown",
        "Unity CLI executable is not on PATH",
        "Unity shim exceeds the 8 KiB limit",
        "Unity shim is not a single literal native executable forwarding argv",
        "Unity shim native CLI target is missing or unsupported",
        "Unity shim native path contains unsupported expansion or is not absolute",
        "Windows Unity launcher is not a native executable or supported shim",
        "all open scenes must be saved and clean; helper will not save",
        "another helper holds the project operation lock",
        "another persisted operation unresolved; no dispatch or fresh completion",
        "both start and status ID paths are required",
        "build completed without genuine Succeeded/zero-error evidence",
        "build operation running or idle state unverified",
        "build scene must be saved inside the project",
        "build scene path must be a string",
        "build scenes must be a nonempty array of saved paths",
        "caller deadline exhausted",
        "command schema changed since dispatch; no mutation or inferred success",
        "compilation failed or complete error evidence missing",
        "compile resume lacks a verified Editor-session identity; retained status is not proof",
        "complete per-test passing evidence missing",
        "console error evidence not empty (no implicit log clear)",
        "contract ID paths must be dotted object keys",
        "contract must be a JSON object",
        "contract must name the exact supported grouped routes",
        "correlated completion with evidence",
        "deadline and read timeout must be finite and positive",
        "direct test response",
        "dispatch acknowledged",
        "dispatch outcome not yet known",
        "editor must be ready/stopped in the requested project",
        "empty or invalid engine operation ID",
        "existing project directory and safe operation ID required",
        "flag-like or NUL-containing parameter value",
        "invalid parameter name",
        "missing, reloaded, or unrecognized operation status",
        "no tests executed",
        "no verified correlated status contract; retained results are not proof",
        "not dispatched",
        "only structured tool parameters allowed; no detach/global flags",
        "operation ID reused with different project/parameters/contract",
        "operation failed",
        "operation state directory must stay inside project",
        "operation state must be a JSON object",
        "operation still running",
        "persisted dispatch guard has no state record; no redispatch",
        "poll interval must be finite and positive",
        "project helper busy; no operation dispatched",
        "requested build artifact missing or output path mismatched",
        "response must be an object",
        "saved scene evidence missing",
        "scene result schema changed",
        "start response did not prove completion or acceptance",
        "status ID not correlated with dispatched request",
        "test operation running or idle state unverified",
        "test pass count does not equal total",
        "test summary counts must be nonnegative integers",
        "unity list changed: expected data.tools array",
        "tests have nonpassing Failed",
        "tests have nonpassing Skipped",
        "tests have nonpassing Inconclusive",
        "OS operation unavailable",
        "Operation deadline expired",
        "Operation evidence unavailable",
        "Unity CLI response unavailable",
        "Invalid operation contract or response",
        "Operation outcome unavailable",
        "missing evidence field",
        "required grouped route unavailable",
        "missing parameter schema",
        "unsupported/missing parameters",
    }
)
_SAFE_CLI_PREFIXES: tuple[str, ...] = (
    "application returned ok:false/success:false",
    "CLI returned application errors",
    "CLI did not return one complete JSON object",
    "CLI exited unsuccessfully",
)


def safe_reason(value):  # noqa: C901
    """Normalize a receipt reason without serializing foreign exception text."""
    error = value if isinstance(value, BaseException) else None
    raw = (
        error.args[0]
        if error is not None and len(error.args) == 1
        else value
        if error is None
        else None
    )
    if type(raw) is str and len(raw) <= 2048:
        if raw in _SAFE_REASONS:
            return raw
        for prefix in _SAFE_CLI_PREFIXES:
            if raw == prefix + "; unrecognized diagnostic withheld":
                return raw
            for code, message in _DIAGNOSTIC_MESSAGES.items():
                allowed = prefix + ": " + code + ": " + message
                if raw == allowed:
                    return allowed
        for prefix in (
            "missing evidence field:",
            "required grouped route unavailable:",
            "missing parameter schema for",
            "unsupported/missing parameters for",
        ):
            if raw.startswith(prefix):
                return prefix.removesuffix(":").removesuffix(" for")
        if raw.startswith("observation unavailable: "):
            return "observation unavailable: " + safe_reason(
                raw.removeprefix("observation unavailable: ")
            )
        if raw.endswith("; resume this ID, never resubmit"):
            return (
                safe_reason(raw.removesuffix("; resume this ID, never resubmit"))
                + "; resume this ID, never resubmit"
            )
        match = re.fullmatch(r"OS operation unavailable \(([A-Z0-9_]+)\)", raw)
        if match and match[1] in errno.errorcode.values():
            return "OS operation unavailable (" + match[1] + ")"
    if isinstance(error, TimeoutError):
        return "Operation deadline expired"
    if isinstance(error, OSError):
        code = errno.errorcode.get(error.errno) if type(error.errno) is int else None
        return "OS operation unavailable" + (" (" + code + ")" if code else "")
    if isinstance(error, EvidenceError):
        return "Operation evidence unavailable"
    if isinstance(error, ApplicationError):
        return "Unity CLI response unavailable"
    if isinstance(error, (ValueError, KeyError, TypeError)):
        return "Invalid operation contract or response"
    return "Operation outcome unavailable"


def check_application(response):
    if not isinstance(response, dict):
        raise ContractError("response must be an object")
    cause = safe_cli_diagnostic(
        response.get("errors") or response.get("error") or response.get("message")
    )
    suffix = ": " + cause if cause else "; unrecognized diagnostic withheld"
    if response.get("ok") is False or response.get("success") is False:
        raise ApplicationError("application returned ok:false/success:false" + suffix)
    if response.get("errors") and "data" in response:
        raise ApplicationError("CLI returned application errors" + suffix)


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def field(value, path):
    for key in path.split("."):
        if not isinstance(value, dict) or key not in value:
            raise ContractError(f"missing evidence field: {path}")
        value = value[key]
    return value


def operation_contract(kind, supplied=None):
    start, status = {
        "compile": ("script recompile", "script recompile_status"),
        "test": ("test run", "test status"),
        "build": ("build run", "build status"),
    }[kind]
    contract = {"start": start, "status": status}
    if kind == "build":
        contract.update(start_id_path="buildId", status_id_path="buildId")
    if supplied is not None:
        if not isinstance(supplied, dict):
            raise ContractError("contract must be a JSON object")
        allowed = {"start", "status", "start_id_path", "status_id_path"}
        if set(supplied) - allowed or any(
            supplied.get(k) != v
            for k, v in contract.items()
            if k in ("start", "status")
        ):
            raise ContractError("contract must name the exact supported grouped routes")
        contract.update(supplied)
    for key in ("start_id_path", "status_id_path"):
        if key in contract and not re.fullmatch(
            r"[A-Za-z_][A-Za-z0-9_.]*", contract[key]
        ):
            raise ContractError("contract ID paths must be dotted object keys")
    if ("start_id_path" in contract) != ("status_id_path" in contract):
        raise ContractError("both start and status ID paths are required")
    return contract


class ProjectLock:
    """OS-released lock: a crashed helper must not leave a stealable stale lock."""

    def __init__(self, directory):
        self.path = directory / "lock"
        self.file = None

    def __enter__(self):
        self.file = open(self.path, "a+b")
        if os.fstat(self.file.fileno()).st_size == 0:
            self.file.write(b"0")
            self.file.flush()
        self.file.seek(0)
        try:
            if os.name == "nt":
                import msvcrt

                msvcrt.locking(self.file.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(self.file, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            self.file.close()
            self.file = None
            raise BlockingIOError(
                "another helper holds the project operation lock"
            ) from None
        return self

    def __exit__(self, *_):
        # Closing the descriptor releases flock / Windows byte-range locking.
        self.file.close()


def sync_directory(directory):
    if os.name != "nt":
        descriptor = os.open(directory, os.O_RDONLY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)


def clear_active(path, operation_id):
    if path.exists() and load(path).get("operation_id") == operation_id:
        path.unlink()
        sync_directory(path.parent)


def save(path, value):
    if isinstance(value, dict) and "reason" in value:
        value = {**value, "reason": safe_reason(value["reason"])}
    fd, name = tempfile.mkstemp(dir=path.parent, prefix=".operation-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(value, stream, sort_keys=True)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
        sync_directory(path.parent)
    finally:
        if os.path.exists(name):
            os.unlink(name)


def load(path):
    with path.open(encoding="utf-8") as stream:
        value = json.load(stream)
    if not isinstance(value, dict):
        raise ContractError("operation state must be a JSON object")
    return value


def validate_catalog(tools, calls):
    indexed = {tool["name"]: tool for tool in tools}
    signatures = {}
    for command, params in calls:
        if command not in indexed:
            raise ContractError(f"required grouped route unavailable: {command}")
        schema = indexed[command].get("parameters")
        if not isinstance(schema, list):
            raise ContractError(f"missing parameter schema for {command}")
        names = {item["name"] for item in schema}
        required = {item["name"] for item in schema if item.get("required") is True}
        if set(params) - names or required - set(params):
            raise ContractError(f"unsupported/missing parameters for {command}")
        signatures[command] = schema
    return digest(signatures)


def read_call(transport, command, params, budget):
    result = transport.call(command, params, budget)
    budget.check()
    check_application(result)
    return result


def preflight(project, transport, budget, kind):
    editor = read_call(transport, "editor status", {}, budget)
    editor_project = editor.get("projectPath")
    if (
        not isinstance(editor_project, str)
        or not editor_project
        or editor.get("status") != "ready"
        or editor.get("compiling") is not False
        or editor.get("domainReloadInProgress") is not False
        or editor.get("playMode") != "stopped"
        or Path(editor_project).resolve() != project
    ):
        raise ContractError("editor must be ready/stopped in the requested project")
    tests = read_call(transport, "test status", {}, budget)
    build = read_call(transport, "build status", {}, budget)
    if tests.get("status") not in ("no_tests", "completed"):
        raise ContractError("test operation running or idle state unverified")
    if build.get("status") not in ("idle", "completed"):
        raise ContractError("build operation running or idle state unverified")
    if kind in ("test", "build"):
        scenes = read_call(transport, "scene list_open", {}, budget)
        rows = scenes.get("scenes")
        if not isinstance(rows, list) or not rows or scenes.get("count") != len(rows):
            raise ContractError("saved scene evidence missing")
        for scene in rows:
            if not isinstance(scene, dict):
                raise ContractError("scene result schema changed")
            path = (project / scene.get("path", "")).resolve()
            if (
                scene.get("isLoaded") is not True
                or scene.get("isDirty") is not False
                or not path.is_relative_to(project)
                or path.suffix != ".unity"
                or not path.is_file()
            ):
                raise ContractError(
                    "all open scenes must be saved and clean; helper will not save"
                )
    return {"test": tests, "build": build}


def test_evidence(result):
    summary = field(result, "Summary")
    total = field(summary, "Total")
    if not isinstance(total, int) or isinstance(total, bool) or total <= 0:
        raise EvidenceError("no tests executed")
    for key in ("Passed", "Failed", "Skipped", "Inconclusive"):
        count = field(summary, key)
        if not isinstance(count, int) or isinstance(count, bool) or count < 0:
            raise ContractError("test summary counts must be nonnegative integers")
    for key in ("Failed", "Skipped", "Inconclusive"):
        if field(summary, key) != 0:
            raise EvidenceError(f"tests have nonpassing {key}")
    if field(summary, "Passed") != total:
        raise ContractError("test pass count does not equal total")
    rows = field(result, "Results")
    if (
        not isinstance(rows, list)
        or len(rows) != total
        or any(
            not isinstance(row, dict)
            or row.get("Status") != "Passed"
            or not isinstance(row.get("FullName"), str)
            or not row["FullName"]
            for row in rows
        )
    ):
        raise ContractError("complete per-test passing evidence missing")
    return {"total": total, "passed": total}


def completed_evidence(kind, result, state, project, transport, budget):
    if kind == "test":
        return test_evidence(result)
    if kind == "compile":
        if (
            result.get("failed") is not False
            or result.get("compilationFailed") is not False
            or result.get("errors") != []
        ):
            raise EvidenceError("compilation failed or complete error evidence missing")
        logs = read_call(
            transport, "console get", {"level": "error", "tail": 50}, budget
        )
        if logs.get("returned") != 0:
            raise EvidenceError(
                "console error evidence not empty (no implicit log clear)"
            )
        return {"compilationFailed": False, "consoleErrors": 0}
    if (
        result.get("result") != "Succeeded"
        or result.get("totalErrors") != 0
        or result.get("errors") != []
    ):
        raise EvidenceError(
            "build completed without genuine Succeeded/zero-error evidence"
        )
    path = Path(field(result, "outputPath"))
    if not path.is_absolute():
        path = project / path
    wanted = Path(state["params"].get("outputPath", ""))
    if not wanted.is_absolute():
        wanted = project / wanted
    if (
        path.resolve() != wanted.resolve()
        or not path.is_file()
        or path.stat().st_size <= 0
    ):
        raise ContractError(
            "requested build artifact missing or output path mismatched"
        )
    return {"outputPath": str(path), "bytes": path.stat().st_size}


def observe(state, project, transport, budget):
    result = read_call(transport, state["contract"]["status"], {}, budget)
    state["last_status"] = result.get("status")
    engine_id = state.get("engine_id")
    if "status_id_path" in state["contract"]:
        observed_id = field(result, state["contract"]["status_id_path"])
        if engine_id is None or observed_id != engine_id:
            state.update(
                status="unknown",
                reason="status ID not correlated with dispatched request",
            )
            return
    elif not state.get("acknowledged") or state["kind"] == "test":
        state.update(
            status="unknown",
            reason="no verified correlated status contract; retained results are not proof",
        )
        return
    phase = result.get("status")
    if phase in ("queued", "building", "compiling", "running"):
        state.update(status="pending", reason="operation still running")
    elif phase in ("completed", "up_to_date"):
        evidence = completed_evidence(
            state["kind"], result, state, project, transport, budget
        )
        budget.check()
        state.update(
            status="success",
            reason="correlated completion with evidence",
            evidence=evidence,
        )
    elif phase == "failed":
        state.update(status="failure", reason="operation failed")
    else:
        state.update(
            status="unknown",
            reason="missing, reloaded, or unrecognized operation status",
        )


def dispatch(state, path, active, project, transport, budget):
    # A build reads scene assets from disk; refuse dirty Editor state rather
    # than silently producing an APK from stale saved scenes.
    if state["kind"] == "build" and "scenes" in state["params"]:
        scenes = state["params"]["scenes"]
        if not isinstance(scenes, list) or not scenes:
            raise ContractError("build scenes must be a nonempty array of saved paths")
        for scene in scenes:
            if not isinstance(scene, str):
                raise ContractError("build scene path must be a string")
            saved = (project / scene).resolve()
            if (
                not saved.is_relative_to(project)
                or saved.suffix != ".unity"
                or not saved.is_file()
            ):
                raise ContractError("build scene must be saved inside the project")
    preflight(project, transport, budget, state["kind"])
    # Both files are durable BEFORE the only mutation. A crash here is unknown,
    # even if it happens before the request reaches Unity. Never retry it.
    state.update(
        attempted=True, status="unknown", reason="dispatch outcome not yet known"
    )
    save(active, {"operation_id": state["operation_id"]})
    save(path, state)
    result = read_call(transport, state["contract"]["start"], state["params"], budget)
    state["acknowledged"] = True
    if "start_id_path" in state["contract"]:
        engine_id = field(result, state["contract"]["start_id_path"])
        if not isinstance(engine_id, str) or not engine_id:
            raise ContractError("empty or invalid engine operation ID")
        state["engine_id"] = engine_id
    if state["kind"] == "test" and "Summary" in result:
        state.update(
            status="success",
            evidence=test_evidence(result),
            reason="direct test response",
        )
    elif result.get("status") in ("queued", "compiling", "running"):
        state.update(status="pending", reason="dispatch acknowledged")
    else:
        state.update(
            status="unknown",
            reason="start response did not prove completion or acceptance",
        )
    save(path, state)


def report(state, timed_out=False):
    return {
        "ok": state["status"] == "success" and not timed_out,
        "reused": False,
        "fresh_verification": False,
        "evidence_origin": "current_invocation",
        "operation_id": state["operation_id"],
        "engine_operation_id": state.get("engine_id"),
        "status": state["status"],
        "terminal": state["status"] in ("success", "failure") and not timed_out,
        "caller_timed_out": timed_out,
        "reason": safe_reason(state["reason"]),
        "provenance": state.get("provenance", {}),
        "evidence": state.get("evidence", {}),
    }


def run_operation(
    kind,
    project,
    operation_id,
    params=None,
    *,
    transport=None,
    budget=None,
    contract=None,
    poll_interval=2,
):
    project = Path(project).resolve()
    if not project.is_dir() or not re.fullmatch(
        r"[A-Za-z0-9][A-Za-z0-9_-]{0,79}", operation_id
    ):
        raise ContractError("existing project directory and safe operation ID required")
    params = {} if params is None else params
    if not isinstance(params, dict) or set(params) & {
        "detach",
        "help",
        "project-path",
        "format",
        "proxy-disable",
    }:
        raise ContractError(
            "only structured tool parameters allowed; no detach/global flags"
        )
    if not math.isfinite(poll_interval) or poll_interval <= 0:
        raise ContractError("poll interval must be finite and positive")
    contract = operation_contract(kind, contract)
    budget = budget or Budget()
    transport = transport or CLITransport(project)
    directory = project / ".agent-operations"
    directory.mkdir(exist_ok=True)
    sync_directory(project)
    if not directory.resolve().is_relative_to(project):
        raise ContractError("operation state directory must stay inside project")
    identity = digest(
        {"project": str(project), "kind": kind, "params": params, "contract": contract}
    )
    state = {
        "operation_id": operation_id,
        "identity": identity,
        "kind": kind,
        "params": params,
        "contract": contract,
        "attempted": False,
        "status": "unknown",
        "reason": "not dispatched",
    }
    try:
        with ProjectLock(directory):
            return _locked_run(
                state, directory, project, transport, budget, poll_interval
            )
    except BlockingIOError:
        state.update(
            status="pending", reason="project helper busy; no operation dispatched"
        )
        return report(state)


def _prepare_contract(state, transport, budget):
    calls = [
        ("editor status", {}),
        ("test status", {}),
        ("build status", {}),
        (state["contract"]["start"], state["params"]),
        (state["contract"]["status"], {}),
    ]
    if state["kind"] in ("test", "build"):
        calls.append(("scene list_open", {}))
    if state["kind"] == "compile":
        calls.append(("console get", {"level": "error", "tail": 50}))
    schema = validate_catalog(transport.catalog(budget), calls)
    budget.check()
    if state.get("schema") and state["schema"] != schema:
        raise ContractError(
            "command schema changed since dispatch; no mutation or inferred success"
        )
    state["schema"] = schema
    state["provenance"] = {
        "transport": "unity-cli",
        "start": state["contract"]["start"],
        "status": state["contract"]["status"],
        "schema_sha256": schema,
        "request_sha256": state["identity"],
    }


def _observe_until_done(state, path, project, transport, budget, poll_interval):
    while state["status"] not in ("success", "failure"):
        try:
            observe(state, project, transport, budget)
        except TimeoutError:
            raise
        except (OSError, ApplicationError) as exc:
            state.update(
                status="unknown", reason="observation unavailable: " + safe_reason(exc)
            )
        save(path, state)
        if state["status"] in ("success", "failure"):
            break
        if state["status"] == "unknown" and (
            not state.get("acknowledged")
            or (state["kind"] == "test" and "status_id_path" not in state["contract"])
        ):
            break
        budget.pause(poll_interval)


def _locked_run(state, directory, project, transport, budget, poll_interval):  # noqa: C901
    path, active = (
        directory / (state["operation_id"] + ".json"),
        directory / "active.json",
    )
    if active.exists() and not path.exists():
        state.update(
            status="unknown",
            reason="persisted dispatch guard has no state record; no redispatch",
        )
        return report(state)
    if path.exists():
        previous = load(path)
        if previous.get("identity") != state["identity"]:
            raise ContractError(
                "operation ID reused with different project/parameters/contract"
            )
        state = previous
    if active.exists() and load(active).get("operation_id") != state["operation_id"]:
        state.update(
            status="unknown",
            reason="another persisted operation unresolved; no dispatch or fresh completion",
        )
        return report(state)
    if state["status"] in ("success", "failure"):
        clear_active(active, state["operation_id"])
        result = report(state)
        result["reused"] = True
        result["fresh_verification"] = False
        result["evidence_origin"] = "retained_receipt"
        return result
    if state["attempted"] and state["kind"] == "compile":
        state.update(
            status="unknown",
            reason="compile resume lacks a verified Editor-session identity; retained status is not proof",
        )
        return report(state)
    timed_out = False
    try:
        _prepare_contract(state, transport, budget)
        if not state["attempted"]:
            dispatch(state, path, active, project, transport, budget)
        _observe_until_done(state, path, project, transport, budget, poll_interval)
        budget.check()
    except TimeoutError as exc:
        timed_out = True
        if state["status"] not in ("pending", "unknown"):
            state["status"] = "unknown"
        state["reason"] = safe_reason(exc) + "; resume this ID, never resubmit"
    except EvidenceError as exc:
        state.update(status="failure", reason=safe_reason(exc))
    except ApplicationError as exc:
        state.update(
            status="unknown" if state["attempted"] else "failure",
            reason=safe_reason(exc),
        )
    except (OSError, ValueError, KeyError, TypeError) as exc:
        # A preflight refusal is terminal and has made no mutation. Once a
        # mutation may have been sent, malformed/failed responses are unknown.
        state.update(
            status="unknown" if state["attempted"] else "failure",
            reason=safe_reason(exc),
        )
    save(path, state)
    if state["status"] in ("success", "failure"):
        clear_active(active, state["operation_id"])
    return report(state, timed_out)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("compile", "test", "build"))
    parser.add_argument("--project-path", required=True)
    parser.add_argument("--operation-id", default=None)
    parser.add_argument("--params", default="{}")
    parser.add_argument("--contract", type=Path)
    parser.add_argument("--deadline", type=float, default=None)
    parser.add_argument("--read-timeout", type=float, default=None)
    parser.add_argument("--poll-interval", type=float, default=2)
    args = parser.parse_args(argv)
    operation_id = args.operation_id or uuid.uuid4().hex
    deadline = (
        args.deadline
        if args.deadline is not None
        else {"compile": 90, "test": 300, "build": 600}[args.operation]
    )
    read_timeout = (
        args.read_timeout
        if args.read_timeout is not None
        else (max(1.0, deadline - 20) if args.operation == "test" else 10)
    )
    try:
        result = run_operation(
            args.operation,
            args.project_path,
            operation_id,
            json.loads(args.params),
            contract=load(args.contract) if args.contract else None,
            budget=Budget(deadline, read_timeout),
            poll_interval=args.poll_interval,
        )
    except (OSError, ValueError) as exc:
        result = {
            "ok": False,
            "operation_id": operation_id,
            "status": "failure",
            "terminal": True,
            "reused": False,
            "fresh_verification": False,
            "evidence_origin": "none",
            "reason": safe_reason(exc),
        }
    print(json.dumps(result, separators=(",", ":")))
    return 0 if result["ok"] else 1 if result["status"] == "failure" else 2


if __name__ == "__main__":
    sys.exit(main())
