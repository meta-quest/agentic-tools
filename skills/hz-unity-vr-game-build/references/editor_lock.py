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

"""Editor-lock precondition for the AI-native headless APK build path.

A headless ``unity build`` needs the Editor closed -- Unity holds a single-instance
project lock (``Temp/UnityLockfile``) while a project is open. Worse, writing an
``Assets/Editor/*.cs`` build script into an *open* project forces a live
recompile / domain reload that can discard unsaved work. So the lock MUST be
checked BEFORE any file is written into the project and BEFORE ``unity build``
runs -- not after.

This module is the single reusable enforcement point for that rule. It never
proposes "kill the Unity process" as a default: killing discards unsaved work,
so it is always ranked LAST and flagged as requiring explicit confirmation.

Reusable API (stdlib-only, cross-platform):
    check_editor_lock(project_path)   -> dict   (never raises; the query)
    assert_unlocked(project_path)     -> dict   (raises EditorLockedError; the gate)

CLI:
    python editor_lock.py check [--project PATH] [--json]
        Print the lock status + ranked resolutions (human-readable by default,
        machine-readable JSON with --json). Exit 0 (informational).
    python editor_lock.py guard [--project PATH]
        Enforcement gate for build wrappers. Exit 0 if the project is unlocked;
        exit 3 (LOCKED) with safe-resolution guidance if it is locked. Wrap the
        build so it CANNOT proceed while locked:
            python editor_lock.py guard --project "$UNITY_PROJECT_PATH" || exit 3
            # ... only now author Builder.AndroidBuild and run `unity build` ...

Exit codes: 0 ok / unlocked, 1 error, 2 usage, 3 locked (guard).
"""

import base64
import json
import os
import subprocess
import sys


# Unity writes this file (relative to the project root) while the project is
# open in an interactive Editor, and removes it on a clean shutdown. Same path
# on Windows, macOS and Linux.
LOCKFILE_RELPATH = os.path.join("Temp", "UnityLockfile")

# Resolution identifiers -- stable strings callers/tests can key on.
BUILD_THROUGH_OPEN_EDITOR = "build_through_open_editor"
SAVE_AND_CLOSE_THEN_BUILD = "save_and_close_then_build"
KILL_UNITY_PROCESS = "kill_unity_process"

# The safe default when a headless artifact is genuinely required.
SAFE_DEFAULT_HEADLESS = SAVE_AND_CLOSE_THEN_BUILD


def _resolutions():
    """Ranked lock resolutions, safest first, destructive last.

    Ordering is a hard contract: the two non-destructive
    paths come first, and the destructive "kill" path is always last and always
    gated behind explicit confirmation.
    """
    return [
        {
            "id": BUILD_THROUGH_OPEN_EDITOR,
            "safe": True,
            "destructive": False,
            "requires_confirmation": False,
            "summary": (
                "Build through the already-open Editor (drive a Pipeline-backed "
                "executeMethod-style build) -- no close, no project write needed."
            ),
        },
        {
            "id": SAVE_AND_CLOSE_THEN_BUILD,
            "safe": True,
            "destructive": False,
            "requires_confirmation": False,
            "summary": (
                "Safe default for a headless artifact: save the open scene, close "
                "the Editor gracefully, confirm the lock is gone, then build."
            ),
        },
        {
            "id": KILL_UNITY_PROCESS,
            "safe": False,
            "destructive": True,
            "requires_confirmation": True,
            "summary": (
                "LAST RESORT ONLY -- discards unsaved work. Offer only with explicit "
                "user confirmation. Any pkill/pgrep MUST include the project name "
                "(never a blanket 'Unity.*-projectpath') so other projects' editors "
                "survive."
            ),
        },
    ]


def _leading_int(text):
    """Return the leading integer of a whitespace-delimited line, or None."""
    text = text.strip()
    if not text:
        return None
    head = text.split()[0]
    return int(head) if head.isdigit() else None


def _first_token(command_line):
    """Return the command line's first token, honoring a quoted leading path.

    Windows CommandLine strings (from WMI/CIM) quote the executable path when it
    contains spaces -- the overwhelmingly common case, since the default install
    is under `C:\\Program Files\\Unity\\...`. A plain whitespace split would cut
    that off at the first embedded space (e.g. `"C:\\Program`), never matching a
    real Unity binary and silently failing to detect the Editor is open.
    """
    text = command_line.strip()
    if not text:
        return ""
    if text[0] in ("'", '"'):
        end = text.find(text[0], 1)
        if end != -1:
            return text[1:end]
    return text.split(None, 1)[0]


def _is_unity_executable(command_line):
    """True if the command line's own executable (first token) is a Unity Editor binary.

    The Windows scans already filter at the OS-query level (`Name='Unity.exe'`), so
    this is a no-op there. On Unix, `_scan_unix` lists *every* process via `ps
    axww`, so without this check `_matches_project` would match on the project
    path/basename appearing anywhere in the command line -- including in the
    argv of the `editor_lock.py guard --project <path>` invocation itself (its own
    `--project` argument *is* the project path), which made `guard` self-match and
    report LOCKED unconditionally. Requiring the executable's basename to actually
    be a Unity binary rules that out, along with any other unrelated tool that
    happens to be invoked with the project path on its command line.
    """
    first = _first_token(command_line)
    # Split on both separators, not just os.sep: a Windows CommandLine is always
    # backslash-delimited regardless of which OS this module happens to run on
    # (e.g. these strings are also fed through in Linux-hosted unit tests).
    exe = first.replace("\\", "/").rsplit("/", 1)[-1].lower()
    return exe in ("unity", "unity.exe")


_PATH_TOKEN_BOUNDARY = (" ", "\t", '"', "'", "/", "\\")


def _path_boundary_match(haystack, needle):
    """True if `needle` occurs in `haystack` as a complete path token.

    A plain substring check treats `needle` as present even when it is only a
    *prefix* of a longer, unrelated name -- e.g. needle `/a/bar` is a literal
    substring of `/a/barish` (a sibling project with a shared prefix) or of
    `-projectPath /a/bar2`. Require whatever immediately follows the match to
    actually end the path component: end of string, whitespace, a closing
    quote, or another path separator.
    """
    start = 0
    while True:
        idx = haystack.find(needle, start)
        if idx == -1:
            return False
        end = idx + len(needle)
        if end >= len(haystack) or haystack[end] in _PATH_TOKEN_BOUNDARY:
            return True
        start = idx + 1


def _matches_project(command_line, project_abs, base):
    """True if a command line looks like an interactive Editor for this project.

    Requires the project to appear as a *complete* path component (the absolute
    path, or the basename preceded by a path separator) -- never a bare prefix
    match -- so a short or common basename cannot false-match an unrelated
    process whose project path happens to share it as a prefix (see
    `_path_boundary_match`). Batch/import workers are excluded so a headless
    build of the same project is not mistaken for an interactive lock. The
    command line's own executable must also actually be a Unity binary (see
    `_is_unity_executable`), not merely mention the project path -- otherwise
    `editor_lock.py guard --project <path>` self-matches its own invocation.

    Windows and macOS volumes are conventionally case-insensitive (NTFS, and
    APFS/HFS+ in their default configuration), so the path match is done
    case-insensitively there; Linux paths are case-sensitive, so the match stays
    case-sensitive on Linux.
    """
    if not _is_unity_executable(command_line):
        return False
    if os.name == "nt" or sys.platform == "darwin":
        haystack = command_line.lower()
        needle_abs = project_abs.lower()
        needle_base = (os.sep + base).lower()
    else:
        haystack = command_line
        needle_abs = project_abs
        needle_base = os.sep + base
    if not _path_boundary_match(haystack, needle_abs) and not _path_boundary_match(
        haystack, needle_base
    ):
        return False
    low = command_line.lower()
    if "-batchmode" in low or "assetimportworker" in low:
        return False  # a headless build / import worker, not an interactive lock
    return True


def _powershell_scan_argv():
    """argv for the PowerShell CIM process scan, with the script base64-encoded.

    The script itself needs both quote flavors -- a double-quoted `-Filter` around
    a single-quoted WQL literal, and a double-quoted format string so `$(...)`
    still expands. Handed to PowerShell as a plain `-Command` string, those quotes
    have to survive *two* independent parses (Windows argv decoding, then
    PowerShell's own tokenizer) and they do not survive a third: the moment the
    call is relayed through one more shell -- which is exactly what the AI-native
    build path does when it issues the Editor check from pwsh/cmd instead of
    through this helper -- the inner quotes are stripped and PowerShell exits 1
    with a parse error (`Unexpected token '\\`t$($_.CommandLine)'` /
    `A positional parameter cannot be found that accepts argument
    'Name=Unity.exe'`).

    `-EncodedCommand` removes the whole class of failure: the argument is base64
    (`A-Za-z0-9+/=` only -- no quotes, spaces or shell metacharacters), so it is
    invariant under any number of shell hops and cannot be re-tokenized. The
    payload must be UTF-16LE, which is what PowerShell decodes it as.
    """
    script = (
        "Get-CimInstance Win32_Process -Filter \"Name='Unity.exe'\" | "
        'ForEach-Object { "$($_.ProcessId)`t$($_.CommandLine)" }'
    )
    encoded = base64.b64encode(script.encode("utf-16-le")).decode("ascii")
    return ["powershell", "-NoProfile", "-NonInteractive", "-EncodedCommand", encoded]


def _scan_windows_powershell(project_abs, base):
    """List Editor pids via PowerShell CIM -- the supported replacement for `wmic`.

    Emits one ``<pid>\\t<command line>`` line per Unity.exe process. Preferred over
    `wmic`, which is deprecated and absent from newer Windows images.

    A non-zero exit is raised rather than parsed: PowerShell writes its errors to
    stderr, so a failed scan yields empty stdout, which would otherwise be read as
    the affirmative "no Editor is running" and let a headless build proceed into an
    open project. Raising hands control to `_scan_windows`, which falls back to
    `wmic`.
    """
    argv = _powershell_scan_argv()
    proc = subprocess.run(
        argv,
        capture_output=True,
        text=True,
        timeout=10,
    )
    if proc.returncode != 0:
        stderr = (proc.stderr or "").strip()
        raise RuntimeError(
            f"PowerShell process scan failed (exit {proc.returncode}): {stderr}"
        )
    pids = []
    for line in (proc.stdout or "").splitlines():
        if "\t" not in line:
            continue
        pid_str, command_line = line.split("\t", 1)
        pid_str = pid_str.strip()
        if pid_str.isdigit() and _matches_project(command_line, project_abs, base):
            pids.append(int(pid_str))
    return pids


def _normalize_wmic_newlines(text):
    """Collapse `wmic`'s `\\r\\r\\n` line terminators to a single `\\n`.

    `wmic /format:list` terminates every line with **CR CR LF**, not CR LF. Python's
    `str.splitlines()` treats a bare CR as its own line break, so the extra CR turns
    each terminator into a *spurious blank line* -- and blank lines are exactly what
    `_scan_windows_wmic` uses as the record boundary. The result: `CommandLine=` and
    `ProcessId=` of the same process get split into two half-records, each missing
    the other half, and the scan silently reports that no Editor is running
    (verified on a real Windows 11 host, where wmic returns the live Unity.exe but
    the scan returned []). Normalize first so one terminator is one line break.
    """
    return text.replace("\r\r\n", "\n").replace("\r\n", "\n")


def _decode_wmic_output(raw):
    """Decode raw `wmic` stdout bytes, honoring a UTF-16 / UTF-8 BOM.

    `wmic ... /format:list` commonly emits UTF-16LE with a byte-order mark; a few
    hosts emit UTF-8. Pick the codec from the BOM (falling back to UTF-8), and
    replace undecodable bytes rather than raising so a garbled line just fails to
    match instead of crashing the fallback scan. Line terminators are normalized
    here too (see `_normalize_wmic_newlines`) so callers can rely on blank lines
    meaning "record boundary".
    """
    if not raw:
        return ""
    if isinstance(raw, str):  # capture_output already text-decoded it
        return _normalize_wmic_newlines(raw)
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        return _normalize_wmic_newlines(raw.decode("utf-16", errors="replace"))
    if raw.startswith(b"\xef\xbb\xbf"):
        return _normalize_wmic_newlines(raw.decode("utf-8-sig", errors="replace"))
    return _normalize_wmic_newlines(raw.decode("utf-8", errors="replace"))


def _scan_windows_wmic(project_abs, base):
    """Parse `wmic ... get ProcessId,CommandLine /format:list` (record per process).

    Legacy fallback for older Windows hosts without PowerShell CIM. `/format:list`
    emits one `Key=Value` line per property, records separated by blank lines, so
    CommandLine and ProcessId land on *separate* lines and must be correlated per
    record rather than filtered line-by-line.

    `wmic` frequently emits UTF-16LE with a BOM, so its stdout is captured as raw
    bytes and decoded explicitly (never as the ambient text codec) or the parser
    would silently see garbage and return nothing on the very hosts it targets.
    """
    proc = subprocess.run(
        [
            "wmic",
            "process",
            "where",
            "name='Unity.exe'",
            "get",
            "ProcessId,CommandLine",
            "/format:list",
        ],
        capture_output=True,
        timeout=10,
    )
    stdout = _decode_wmic_output(proc.stdout)
    pids = []
    command_line = ""
    pid = None
    for raw in stdout.splitlines():
        line = raw.strip()
        if not line:  # record boundary
            if pid is not None and _matches_project(command_line, project_abs, base):
                pids.append(pid)
            command_line = ""
            pid = None
            continue
        if line.startswith("CommandLine="):
            command_line = line.split("=", 1)[1]
        elif line.startswith("ProcessId="):
            val = line.split("=", 1)[1].strip()
            pid = int(val) if val.isdigit() else None
    if pid is not None and _matches_project(command_line, project_abs, base):
        pids.append(pid)  # flush the final record (no trailing blank line)
    return pids


def _scan_windows(project_abs, base):
    """Detect interactive Editor pids on Windows.

    Prefer PowerShell CIM (`Get-CimInstance`); fall back to the deprecated `wmic`
    only when PowerShell is unavailable (older hosts). `wmic` is being removed from
    newer Windows images, so it can no longer be the primary path.
    """
    try:
        return _scan_windows_powershell(project_abs, base)
    except Exception:
        return _scan_windows_wmic(project_abs, base)


def _scan_unix(project_abs, base):
    """List Editor pids via `ps` -- cross-platform across Linux and macOS.

    `ps axww -o pid=,command=` prints each pid with its full, untruncated command
    line on both procps (Linux) and BSD (macOS) `ps`, unlike `pgrep -af` whose
    `-a` flag is a Linux-only extension.
    """
    proc = subprocess.run(
        ["ps", "axww", "-o", "pid=,command="],
        capture_output=True,
        text=True,
        timeout=10,
    )
    pids = []
    for line in (proc.stdout or "").splitlines():
        pid = _leading_int(line)
        if pid is None:
            continue
        command_line = line.strip().split(None, 1)[1] if len(line.split()) > 1 else ""
        if _matches_project(command_line, project_abs, base):
            pids.append(pid)
    return pids


def _default_running_project_pids(project_abs):
    """Best-effort scan for interactive Editor processes bound to this project.

    Secondary signal only -- the lockfile is authoritative and cross-platform.
    Never raises and never blocks the build on its own failure: any error (tool
    missing, timeout, permission) yields an empty list.
    """
    base = os.path.basename(os.path.normpath(project_abs))
    if not base:
        return []
    try:
        pids = (
            _scan_windows(project_abs, base)
            if os.name == "nt"
            else _scan_unix(project_abs, base)
        )
    except Exception:
        return []
    return sorted(set(pids))


def check_editor_lock(project_path, running_project_pids_fn=None):
    """Return the lock status for ``project_path``. Never raises.

    Result dict:
        project           absolute project path
        locked            bool
        reasons           list[str] -- why it is (not) locked
        editor_pids       list[int] -- interactive Editor pids found (best-effort)
        resolutions       ranked list (see _resolutions); [] when unlocked
        recommended       id of the top (safe) resolution; None when unlocked
        safe_default      id of the safe headless path; None when unlocked
    """
    project_abs = os.path.abspath(project_path)
    reasons = []

    lockfile = os.path.join(project_abs, LOCKFILE_RELPATH)
    if os.path.isfile(lockfile):
        reasons.append("Temp/UnityLockfile present -- an Editor holds the project lock")

    scan = running_project_pids_fn or _default_running_project_pids
    try:
        pids = list(scan(project_abs) or [])
    except Exception:
        pids = []
    if pids:
        reasons.append(
            "Unity Editor process(es) running for this project: "
            + ", ".join(str(p) for p in pids)
        )

    locked = bool(reasons)
    resolutions = _resolutions() if locked else []
    return {
        "project": project_abs,
        "locked": locked,
        "reasons": reasons,
        "editor_pids": pids,
        "resolutions": resolutions,
        "recommended": resolutions[0]["id"] if resolutions else None,
        "safe_default": SAFE_DEFAULT_HEADLESS if locked else None,
    }


class EditorLockedError(RuntimeError):
    """Raised by assert_unlocked when a build is attempted against a locked project."""

    def __init__(self, status):
        self.status = status
        super().__init__(_format_locked_message(status))


def assert_unlocked(project_path, running_project_pids_fn=None):
    """Enforcement gate: raise EditorLockedError if the project is locked.

    Call this BEFORE writing any build script into the project and BEFORE running
    a headless build. Returns the (unlocked) status dict on success.
    """
    status = check_editor_lock(project_path, running_project_pids_fn)
    if status["locked"]:
        raise EditorLockedError(status)
    return status


def _format_locked_message(status):
    lines = [
        "LOCKED: %s" % status["project"],
        "Do NOT write into the project or start a headless build while it is locked.",
    ]
    for reason in status["reasons"]:
        lines.append("  - " + reason)
    lines.append("Resolve, safest first:")
    for i, res in enumerate(status["resolutions"], 1):
        tag = (
            " [requires explicit confirmation]" if res["requires_confirmation"] else ""
        )
        lines.append("  %d. (%s)%s %s" % (i, res["id"], tag, res["summary"]))
    return "\n".join(lines)


def _parse_args(argv):
    """Return (command, project, want_json) or raise ValueError on misuse."""
    command = None
    project = os.getcwd()
    want_json = False
    it = iter(argv)
    for arg in it:
        if arg == "--project":
            project = next(it, None)
            if project is None or project.startswith("-"):
                raise ValueError("--project requires a path")
        elif arg == "--json":
            want_json = True
        elif arg in ("-h", "--help"):
            command = "help"
        elif command is None and not arg.startswith("-"):
            command = arg
        else:
            raise ValueError("unexpected argument: %s" % arg)
    return command, project, want_json


_USAGE = (
    "usage: editor_lock.py <check|guard> [--project PATH] [--json]\n"
    "  check   print lock status + ranked resolutions, --json for JSON (exit 0)\n"
    "  guard   enforcement gate: exit 0 if unlocked, 3 if locked"
)


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        command, project, want_json = _parse_args(argv)
    except ValueError as e:
        print(json.dumps({"ok": False, "error": str(e)}))
        return 2

    if command in (None, "help"):
        print(_USAGE)
        return 0 if command == "help" else 2

    if command not in ("check", "guard"):
        print(json.dumps({"ok": False, "error": "unknown command: %s" % command}))
        return 2

    try:
        status = check_editor_lock(project)
    except Exception as e:  # defensive -- check_editor_lock shouldn't raise
        print(json.dumps({"ok": False, "error": str(e)}))
        return 1

    if command == "check":
        return _run_check(status, want_json)
    return _run_guard(status, want_json)


def _print_unlocked(status):
    print("UNLOCKED: %s -- safe to build." % status["project"])


def _run_check(status, want_json):
    """`check` is informational: always exit 0, human-readable unless --json."""
    if want_json:
        print(json.dumps({**status, "ok": True}))
    elif status["locked"]:
        print(_format_locked_message(status))
    else:
        _print_unlocked(status)
    return 0


def _run_guard(status, want_json):
    """`guard` gates the build: exit 3 when locked, 0 when safe."""
    if status["locked"]:
        if want_json:
            print(json.dumps({**status, "ok": False, "locked": True}))
        else:
            print(_format_locked_message(status))
        return 3
    if want_json:
        print(json.dumps({"ok": True, "locked": False, "project": status["project"]}))
    else:
        _print_unlocked(status)
    return 0


if __name__ == "__main__":
    sys.exit(main())
