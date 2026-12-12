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

"""Run a scripted playtest through XR Operator and print one summary.

  playtest.py run SCRIPT.json [--out DIR] [--log GODOT_LOG]
  playtest.py example                 print an example script (vr_starter)

A script is {"name": ..., "steps": [...]}. Steps use IWER's MCP verbs and device names
('headset', 'controller-left', 'controller-right'), so one vocabulary drives WebXR apps under
IWER and OpenXR apps on XRSim. Positions are meters ({x,y,z} or [x,y,z]) in local_floor space
(+Y up, -Z forward); orientations are quaternions {x,y,z,w} or IWER euler {pitch,yaw,roll} in
radians, or yaw_deg/pitch_deg (yaw > 0 turns left, pitch > 0 looks up).

  set_transform     {device, position?, orientation? | yaw_deg?/pitch_deg?}
  look_at           {device: headset, target}
  animate_to        {device, position?, orientation? | yaw_deg?/pitch_deg?, duration}
  select            {device: controller-*}      trigger press held for at least two frames
  set_gamepad_state {device, buttons?: [{index, value}], axes?: [{index, value}], hold?}
                    xr-standard indices: buttons 0 trigger, 1 squeeze, 3 stick click, 4 A/X,
                    5 B/Y; axes 2, 3 stick x, y (WebXR: y > 0 is down). Without hold the state
                    stays until changed.
  get_transform     {device}                    get_session_status {}
  capture_canvas    {name, maxWidth?}           saves <out>/<name>.jpg
  wait              {seconds}
  expect            {log: regex, within?: s}    a new matching game-log line since the last action
  note              {text}                      posts to the page's activity feed

Exit code 0 only if every step and expectation passed; <out>/summary.json has the details.
"""

import argparse
import http.client
import json
import math
import os
import re
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xr_operator_mcp import decode_content, McpClient  # noqa: E402

HANDS = {"controller-left": "left", "controller-right": "right"}
BUTTONS = {
    "left": {0: "Trigger", 1: "Grip", 3: "ThumbstickClick", 4: "X", 5: "Y"},
    "right": {0: "Trigger", 1: "Grip", 3: "ThumbstickClick", 4: "A", 5: "B"},
}
# XRSim switches to simulated controllers on the first command and the app re-binds over a
# frame or two; a press sent before that is usually lost.
CONTROLLER_WARMUP_S = 1.5

EXAMPLE = {
    "name": "vr_starter smoke",
    "steps": [
        {"do": "capture_canvas", "name": "start"},
        {"do": "select", "device": "controller-right"},
        {
            "do": "expect",
            "log": 'XRSIM_TEST input .*"trigger_click","pressed":true',
            "within": 3,
        },
        {"do": "set_transform", "device": "headset", "yaw_deg": 30},
        {"do": "capture_canvas", "name": "looking_left"},
        {
            "do": "note",
            "text": "Playtest: the game runs and the right trigger reaches it",
        },
    ],
}


def vec(v, default=None):
    if v is None:
        return default
    if isinstance(v, dict):
        return [float(v.get("x", 0)), float(v.get("y", 0)), float(v.get("z", 0))]
    return [float(x) for x in v]


def quat_mul(a, b):
    ax, ay, az, aw = a
    bx, by, bz, bw = b
    return [
        aw * bx + ax * bw + ay * bz - az * by,
        aw * by - ax * bz + ay * bw + az * bx,
        aw * bz + ax * by - ay * bx + az * bw,
        aw * bw - ax * bx - ay * by - az * bz,
    ]


def euler_quat(yaw, pitch, roll=0.0):
    qy = [0.0, math.sin(yaw / 2), 0.0, math.cos(yaw / 2)]
    qp = [math.sin(pitch / 2), 0.0, 0.0, math.cos(pitch / 2)]
    qr = [0.0, 0.0, math.sin(roll / 2), math.cos(roll / 2)]
    return quat_mul(quat_mul(qy, qp), qr)


def orientation(step):
    o = step.get("orientation")
    if isinstance(o, dict) and "w" in o:
        return [float(o["x"]), float(o["y"]), float(o["z"]), float(o["w"])]
    if isinstance(o, list) and len(o) == 4:
        return [float(x) for x in o]
    if isinstance(o, dict):
        return euler_quat(o.get("yaw", 0.0), o.get("pitch", 0.0), o.get("roll", 0.0))
    if "yaw_deg" in step or "pitch_deg" in step:
        return euler_quat(
            math.radians(step.get("yaw_deg", 0.0)),
            math.radians(step.get("pitch_deg", 0.0)),
        )
    return None


def nlerp(a, b, t):
    if sum(x * y for x, y in zip(a, b)) < 0:
        b = [-x for x in b]
    q = [x + (y - x) * t for x, y in zip(a, b)]
    n = math.sqrt(sum(x * x for x in q)) or 1.0
    return [x / n for x in q]


class Playtest:
    def __init__(self, args):
        port = os.environ.get("AGENTICXR_MCP_PORT", "8720")
        self.mcp = McpClient(
            os.environ.get("XR_OPERATOR_MCP_URL", f"http://127.0.0.1:{port}"), 30
        )
        self.mcp.initialize()
        self.out = args.out
        os.makedirs(self.out, exist_ok=True)
        run_dir = os.environ.get("XRSIM_RUN_DIR", os.path.expanduser("~/.xrsim/run"))
        self.log = args.log or os.path.join(run_dir, "godot.log")
        self.log_mark = self.log_size()
        self.warm = set()
        self.fps = self.web_fps()

    def call(self, tool, arguments):
        result = self.mcp.request("tools/call", {"name": tool, "arguments": arguments})
        content = decode_content(result, "")
        if result.get("isError"):
            raise RuntimeError(f"{tool}: {json.dumps(content)[:300]}")
        return result, content

    def log_size(self):
        try:
            return os.path.getsize(self.log)
        except OSError:
            return 0

    def web_session(self):
        path = os.environ.get(
            "XRSIM_WEB_SESSION_FILE",
            os.path.expanduser("~/.xrsim/web_session.json"),
        )
        try:
            with open(path) as f:
                s = json.load(f)
        except (OSError, ValueError):
            return None
        valid = (
            isinstance(s, dict)
            and isinstance(s.get("port"), int)
            and isinstance(s.get("token"), str)
        )
        return s if valid else None

    # The web endpoint is optional: a missing, stale or unreachable one reads as None.
    def web_request(self, path, body=None):
        s = self.web_session()
        if not s:
            return None
        url = "http://127.0.0.1:%d%s" % (s["port"], path)
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(url, data=data, method="POST" if data else "GET")
        req.add_header("X-XRSim-Token", s["token"])
        req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                reply = json.loads(resp.read() or b"{}")
        except (OSError, ValueError, http.client.HTTPException):
            return None
        return reply if isinstance(reply, dict) else None

    def web_fps(self):
        frame = (self.web_request("/hello") or {}).get("frame")
        fps = frame.get("fps") if isinstance(frame, dict) else None
        return float(fps) if isinstance(fps, (int, float)) else 0.0

    def hold_s(self, requested=None):
        two_frames = 2.5 / self.fps if self.fps > 0 else 0.6
        return max(requested or 0.0, two_frames, 0.3)

    def hand(self, step):
        hand = HANDS.get(step.get("device", ""))
        if not hand:
            raise ValueError("device must be controller-left or controller-right")
        if hand not in self.warm:
            self.call(
                "openxr_set_controller_input",
                {"hand": hand, "component": "Trigger", "value": 0},
            )
            time.sleep(CONTROLLER_WARMUP_S)
            self.warm.add(hand)
        return hand

    def head_pose(self):
        _, content = self.call("openxr_get_head_pose", {"base_space": "local_floor"})
        return content

    def set_pose(self, step, pos, quat, duration=0.0):
        device = step.get("device", "headset")
        if device == "headset":
            args = {"base_space": "local_floor"}
            if pos is not None:
                args["position"] = pos
            if quat is not None:
                args["orientation"] = quat
            self.call("openxr_set_head_pose", args)
            return
        args = {
            "hand": self.hand(step),
            "base_space": "local_floor",
            "duration_seconds": duration,
        }
        if pos is not None:
            args["position"] = pos
        if quat is not None:
            args["orientation"] = quat
        self.call("openxr_set_controller_pose", args)
        if duration:
            time.sleep(duration)

    def do_set_transform(self, step):
        self.set_pose(step, vec(step.get("position")), orientation(step))
        return {}

    def do_look_at(self, step):
        pos = self.head_pose()["position"]
        d = [t - p for t, p in zip(vec(step["target"]), pos)]
        yaw = math.atan2(-d[0], -d[2])
        pitch = math.atan2(d[1], math.hypot(d[0], d[2]))
        self.call(
            "openxr_set_head_pose",
            {"base_space": "local_floor", "orientation": euler_quat(yaw, pitch)},
        )
        return {
            "yaw_deg": round(math.degrees(yaw), 1),
            "pitch_deg": round(math.degrees(pitch), 1),
        }

    def do_animate_to(self, step):
        duration = float(step.get("duration", 1.0))
        pos, quat = vec(step.get("position")), orientation(step)
        if step.get("device", "headset") != "headset":
            self.set_pose(step, pos, quat, duration)
            return {}
        start = self.head_pose()
        n = max(2, int(duration * 10))
        for i in range(1, n + 1):
            t = i / n
            p = (
                [a + (b - a) * t for a, b in zip(start["position"], pos)]
                if pos
                else None
            )
            q = nlerp(start["orientation"], quat, t) if quat else None
            self.set_pose(step, p, q)
            time.sleep(duration / n)
        return {}

    def do_select(self, step):
        hold = self.hold_s(step.get("hold"))
        hand = self.hand(step)
        self.call(
            "openxr_set_controller_input",
            {
                "hand": hand,
                "component": "Trigger",
                "value": 1,
                "auto_release": True,
                "hold_duration": hold,
            },
        )
        time.sleep(hold + 0.2)
        return {"hold_s": round(hold, 2)}

    def do_set_gamepad_state(self, step):
        hand = self.hand(step)
        hold = step.get("hold")
        sets = []
        for b in step.get("buttons", []):
            comp = BUTTONS[hand].get(int(b["index"]))
            if not comp:
                raise ValueError(f"unsupported button index {b['index']}")
            sets.append({"component": comp, "value": float(b.get("value", 1))})
        for a in step.get("axes", []):
            index = int(a["index"])
            if index not in (2, 3):
                raise ValueError(f"unsupported axis index {index}")
            value = float(a["value"])
            sets.append(
                {
                    "component": "Thumbstick",
                    "sub_component": "X" if index == 2 else "Y",
                    "value": value if index == 2 else -value,
                }
            )
        for s in sets:
            args = {"hand": hand, **s}
            if hold is not None:
                args.update(auto_release=True, hold_duration=self.hold_s(hold))
            self.call("openxr_set_controller_input", args)
        if hold is not None:
            time.sleep(self.hold_s(hold) + 0.2)
        return {"inputs": len(sets)}

    def do_get_transform(self, step):
        device = step.get("device", "headset")
        if device == "headset":
            return self.head_pose()
        _, content = self.call(
            "openxr_get_controller_pose",
            {"hand": self.hand(step), "base_space": "local_floor"},
        )
        return content

    def do_get_session_status(self, step):
        _, content = self.call("openxr_get_session_info", {})
        return content

    def do_capture_canvas(self, step):
        time.sleep(self.hold_s() / 2)  # the frame trails input by about one frame
        result, content = self.call(
            "openxr_capture_composited_image",
            {"image_format": "jpeg", "max_dimension": int(step.get("maxWidth", 1024))},
        )
        if not any(item.get("type") == "image" for item in result.get("content", [])):
            raise RuntimeError(f"no image in the capture: {json.dumps(content)[:300]}")
        path = os.path.join(self.out, f"{step.get('name', 'frame')}.jpg")
        decode_content(result, path)
        return {"saved": path}

    def do_wait(self, step):
        time.sleep(float(step.get("seconds", 1.0)))
        return {}

    def do_expect(self, step):
        pattern = re.compile(step["log"])
        deadline = time.time() + float(step.get("within", 3.0))
        while True:
            try:
                with open(self.log, "rb") as f:
                    f.seek(self.log_mark)
                    for line in f.read().decode("utf-8", "replace").splitlines():
                        if pattern.search(line):
                            return {"line": line.strip()[:200]}
            except OSError:
                pass
            if time.time() > deadline:
                raise AssertionError(
                    f"no new log line matching {step['log']!r} within {step.get('within', 3.0)}s"
                )
            time.sleep(0.2)

    def do_note(self, step):
        r = self.web_request(
            "/events",
            {
                "kind": "note",
                "name": "playtest",
                "detail": step["text"],
                "source": "agent",
            },
        )
        return {"posted": bool(r)}

    def run(self, script):
        steps, ok, started = [], True, time.time()
        for i, step in enumerate(script.get("steps", []), 1):
            verb = step.get("do", "")
            fn = getattr(self, "do_" + verb, None)
            if verb not in (
                "expect",
                "wait",
                "note",
                "capture_canvas",
                "get_transform",
                "get_session_status",
            ):
                self.log_mark = self.log_size()
            t0 = time.time()
            try:
                if fn is None:
                    raise ValueError(f"unknown step {verb!r}")
                detail, passed = fn(step), True
            except Exception as e:  # report every failure in the summary and keep going
                detail, passed = {"error": str(e)}, False
            ok = ok and passed
            steps.append(
                {
                    **detail,
                    "step": i,
                    "do": verb,
                    "ok": passed,
                    "s": round(time.time() - t0, 2),
                }
            )
            mark = "ok  " if passed else "FAIL"
            print(f"{mark} {i:2d} {verb:18s} {json.dumps(detail)[:160]}", flush=True)
        summary = {
            "name": script.get("name", ""),
            "ok": ok,
            "seconds": round(time.time() - started, 1),
            "fps": self.fps,
            "steps": steps,
        }
        with open(os.path.join(self.out, "summary.json"), "w") as f:
            json.dump(summary, f, indent=1)
        print(
            f"{'PASS' if ok else 'FAIL'} {summary['name']} in {summary['seconds']}s "
            f"({sum(s['ok'] for s in steps)}/{len(steps)} steps); details: {self.out}/summary.json"
        )
        return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    run = sub.add_parser("run", help="run a playtest script")
    run.add_argument("script")
    run.add_argument("--out", default=os.path.expanduser("~/.xrsim/playtest"))
    run.add_argument(
        "--log",
        help="game log to check 'expect' steps against (default: the run dir's godot.log)",
    )
    sub.add_parser("example", help="print an example script")
    args = ap.parse_args()
    if args.cmd == "example":
        print(json.dumps(EXAMPLE, indent=2))
        return 0
    with open(args.script) as f:
        script = json.load(f)
    return Playtest(args).run(script)


if __name__ == "__main__":
    sys.exit(main())
