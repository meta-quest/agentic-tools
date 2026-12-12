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

"""Drive the Unity Pipeline HTTP API (live-editor control for XRSIM verification) in ONE call —
no shell-quoting / multi-line fragility. Cross-platform (stdlib only).

Usage (run from the Unity project dir, or pass --project):
    python3 "$HOME/.agents/skills/hz-unity-vr-game-build/references/pipeline_exec.py" <command> [json-params]

Examples:
    python .../pipeline_exec.py editor_status
    python .../pipeline_exec.py editor_play
    python .../pipeline_exec.py capture_game_view
    python .../pipeline_exec.py editor_stop
    python .../pipeline_exec.py wait_playing            # convenience: editor_play + poll until playing

It reads the port + bearer token from <project>/Library/Pipeline/.unity-pipeline-port and POSTs
{"command","parameters"} to http://127.0.0.1:<port>/api/exec. Prints the server's JSON response.
Exit code 0 on HTTP success, 1 on error (descriptor missing / connection / non-2xx).

Editor control + capture ONLY. Grab INPUT (openxr_*) is a different server — call the
mcp__metavr__* XR Operator tools directly for that.
"""

import json
import os
import sys
import time
import urllib.error
import urllib.request


def _args(argv):
    proj = os.getcwd()
    rest = []
    it = iter(argv)
    for a in it:
        if a == "--project":
            proj = next(it, proj)
        else:
            rest.append(a)
    return proj, rest


def _descriptor(proj):
    path = os.path.join(proj, "Library", "Pipeline", ".unity-pipeline-port")
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        raise FileNotFoundError(
            "Pipeline descriptor not found at %s (is the editor open with com.unity.pipeline?)"
            % path
        )
    except json.JSONDecodeError as e:
        raise ValueError(
            "Pipeline descriptor at %s is corrupt/malformed JSON: %s" % (path, e)
        )


# Bypass any http_proxy/https_proxy env — a localhost/corporate proxy would otherwise hijack
# the loopback call and 400/hang it.
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _exec(desc, command, params):
    body = json.dumps({"command": command, "parameters": params or {}}).encode("utf-8")
    hdrs = {
        "Authorization": "Bearer " + desc["evalToken"],
        "Content-Type": "application/json",
    }
    # Loopback family depends on the com.unity.pipeline version: 0.3.x binds IPv4 (127.0.0.1),
    # 0.2.x bound IPv6-only ([::1]). Try IPv4 first, fall back to IPv6 on a *connection* error
    # (an HTTP 4xx/5xx means the host answered — surface it, don't retry the other family).
    last = None
    for host in ("127.0.0.1", "[::1]"):
        url = "http://%s:%d/api/exec" % (host, int(desc["port"]))
        req = urllib.request.Request(url, data=body, method="POST", headers=hdrs)
        try:
            with _OPENER.open(req, timeout=120) as r:
                return json.loads(r.read().decode("utf-8", "replace"))
        except urllib.error.HTTPError:
            raise
        except (urllib.error.URLError, OSError) as e:
            last = e
            continue
    raise last if last else RuntimeError("no loopback host reachable")


# The CLI dispatcher intentionally keeps command-specific exit handling in one place.
def main():  # noqa: C901
    proj, rest = _args(sys.argv[1:])
    if not rest:
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": "usage: pipeline_exec.py <command> [json-params] [--project <path>]",
                }
            )
        )
        return 2
    command = rest[0]
    try:
        desc = _descriptor(proj)
    except Exception as e:
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": "no Pipeline descriptor (is the editor open with com.unity.pipeline?): %s"
                    % e,
                }
            )
        )
        return 1

    # Convenience: editor_play then poll editor_status until playing (recovers from the domain reload).
    if command == "wait_playing":
        try:
            _exec(desc, "editor_play", {})
        except Exception:
            pass
        deadline = time.time() + 120
        while time.time() < deadline:
            time.sleep(3)
            try:
                desc = _descriptor(
                    proj
                )  # re-read: watchdog may relaunch on a new port/token
                r = _exec(desc, "editor_status", {})
                res = (r or {}).get("result", {}) or {}
                if (
                    res.get("playMode") == "playing"
                    and not res.get("domainReloadInProgress")
                    and not res.get("compiling")
                ):
                    print(json.dumps(r))
                    return 0
            except Exception:
                continue  # server down during reload -> keep polling
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": "editor did not reach playMode=playing within 120s",
                }
            )
        )
        return 1

    # Convenience: capture the Game view (or Scene view) and SAVE the PNG to <output.png>.
    # Version-tolerant: different com.unity.pipeline builds return the image differently.
    # The build tested at authoring time returns inline base64 (result.base64, savedPath=null),
    # but we also accept a build that writes the file itself and reports its path (savedPath/path).
    # Callers get a stable contract: the PNG ends up at <output.png> regardless. Usage: capture <output.png> [scene]
    if command == "capture":
        if len(rest) < 2:
            print(
                json.dumps(
                    {
                        "ok": False,
                        "error": "usage: pipeline_exec.py capture <output.png> [scene]",
                    }
                )
            )
            return 2
        outpath = rest[1]
        src_cmd = (
            "capture_scene_view"
            if (len(rest) > 2 and rest[2].lower().startswith("scene"))
            else "capture_game_view"
        )
        try:
            r = _exec(desc, src_cmd, {})
        except Exception as e:
            print(json.dumps({"ok": False, "error": str(e)}))
            return 1
        res = (r or {}).get("result", {}) or {}
        # Validate outpath is within project or cwd to prevent accidental system file overwrite.
        abs_outpath = os.path.abspath(outpath)
        abs_proj = os.path.abspath(proj)
        abs_cwd = os.path.abspath(os.getcwd())
        if not (
            abs_outpath.startswith(abs_proj + os.sep)
            or abs_outpath.startswith(abs_cwd + os.sep)
        ):
            print(
                json.dumps(
                    {
                        "ok": False,
                        "error": "refusing to write outside project/cwd: %s (use a path within %s or %s)"
                        % (abs_outpath, abs_proj, abs_cwd),
                    }
                )
            )
            return 1
        parent = os.path.dirname(abs_outpath)
        if parent and not os.path.isdir(parent):
            os.makedirs(parent, exist_ok=True)
        b64 = res.get("base64")
        saved = res.get("savedPath") or res.get("path")
        if b64:
            import base64

            with open(outpath, "wb") as fh:
                fh.write(base64.b64decode(b64))
            bytes_out = os.path.getsize(outpath)
        elif saved and os.path.isfile(saved):
            # A future build wrote the file itself — copy it to the requested path.
            import shutil

            if os.path.abspath(saved) != os.path.abspath(outpath):
                shutil.copyfile(saved, outpath)
            bytes_out = os.path.getsize(outpath)
        else:
            print(
                json.dumps(
                    {
                        "ok": False,
                        "error": "no image in %s result (neither base64 nor a readable savedPath)"
                        % src_cmd,
                        "result": res,
                    }
                )
            )
            return 1
        print(
            json.dumps(
                {
                    "ok": True,
                    "path": outpath,
                    "width": res.get("width"),
                    "height": res.get("height"),
                    "bytes": res.get("bytes") or bytes_out,
                    "source": res.get("source"),
                }
            )
        )
        return 0

    # Generic: run any available command (see GET /api/commands) with optional JSON params (2nd arg).
    params = {}
    if len(rest) > 1 and rest[1].strip():
        try:
            params = json.loads(rest[1])
        except Exception as e:
            print(json.dumps({"ok": False, "error": "bad json params: %s" % e}))
            return 2
    try:
        print(json.dumps(_exec(desc, command, params)))
        return 0
    except urllib.error.HTTPError as e:
        print(
            json.dumps(
                {
                    "ok": False,
                    "error": "HTTP %s: %s"
                    % (e.code, e.read().decode("utf-8", "replace")[:300]),
                }
            )
        )
        return 1
    except Exception as e:
        print(json.dumps({"ok": False, "error": str(e)}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
