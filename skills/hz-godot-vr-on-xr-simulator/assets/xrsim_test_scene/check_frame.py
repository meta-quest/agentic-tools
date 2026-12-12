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

"""Check an XRSim frame of xrsim_test_scene against scene_facts.json.

  check_frame.py --shm [--yaw DEG] [--pitch DEG] [--head-y M]
  check_frame.py --image frame.jpg --yaw -45 [--profile "Meta Quest 2"]

Predicts where each object, the background and the floor should appear for the
given head pose (stage space, yaw > 0 = left) and checks the colors there. Prints a
JSON report; exit code 0 only if every check passes. Needs ffmpeg on PATH for --image.
"""

import argparse
import json
import math
import os
import re
import struct
import subprocess
import sys

WIDTH = 420  # analysis resolution


def load_shm(name: str) -> tuple[int, int, bytes, int]:
    with open("/dev/shm/" + name.lstrip("/"), "rb") as f:
        data = f.read()
    if len(data) < 16:
        raise ValueError(f"{name}: {len(data)} bytes, no frame header")
    w, h, counter, _ = struct.unpack("<4I", data[:16])
    if not (0 < w <= 16384 and 0 < h <= 16384) or len(data) < 16 + w * h * 4:
        raise ValueError(
            f"{name}: header says {w}x{h} but holds {len(data) - 16} pixel bytes"
            " (being re-created after a resize?)"
        )
    rgba = data[16 : 16 + w * h * 4]
    step = max(1, w // WIDTH)
    rows = []
    for y in range(0, h, step):
        row = rgba[y * w * 4 : (y + 1) * w * 4]
        rows.append(bytes(b for x in range(0, w, step) for b in row[x * 4 : x * 4 + 3]))
    return len(range(0, w, step)), len(rows), b"".join(rows), counter


def load_image(path: str) -> tuple[int, int, bytes, int]:
    ppm = subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            path,
            "-vf",
            f"scale={WIDTH}:-2",
            "-frames:v",
            "1",
            "-f",
            "image2pipe",
            "-vcodec",
            "ppm",
            "-",
        ],
        check=True,
        capture_output=True,
    ).stdout
    # Binary PPM: "P6\n<w> <h>\n255\n" then RGB bytes (which may start with whitespace).
    m = re.match(rb"P6\s+(\d+)\s+(\d+)\s+255\s", ppm)
    assert m, "unexpected ffmpeg output"
    w, h = int(m.group(1)), int(m.group(2))
    return w, h, ppm[m.end() : m.end() + w * h * 3], -1


def project(facts: dict, yaw: float, pitch: float, head: list, pos: list):
    """Normalized (x, y) of a stage-space point in the frame, or None if behind/outside."""
    fov = facts["frame"]["fov_deg"]
    dx, dy, dz = pos[0] - head[0], pos[1] - head[1], pos[2] - head[2]
    cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    # Rotate into the head frame (yaw about +Y, then pitch about +X).
    x, z = cy * dx - sy * dz, sy * dx + cy * dz
    cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))
    y, z = cp * dy + sp * z, -sp * dy + cp * z
    if z >= -0.05:
        return None
    tx, ty = x / -z, y / -z
    tl, tr = -math.tan(math.radians(fov["left"])), math.tan(math.radians(fov["right"]))
    tu, td = math.tan(math.radians(fov["up"])), -math.tan(math.radians(fov["down"]))
    return (tx - tl) / (tr - tl), (tu - ty) / (tu - td)


def window_match(
    img, nx: float, ny: float, rgb: list, radius: float, tol: int = 70
) -> float:
    w, h, px = img
    cx, cy, r = int(nx * w), int(ny * h), max(2, int(radius * w))
    hits = total = 0
    for y in range(max(0, cy - r), min(h, cy + r + 1)):
        for x in range(max(0, cx - r), min(w, cx + r + 1)):
            i = (y * w + x) * 3
            total += 1
            if sum((px[i + k] - rgb[k]) ** 2 for k in range(3)) < tol * tol:
                hits += 1
    return hits / total if total else 0.0


def main() -> int:
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    src = ap.add_mutually_exclusive_group(required=True)
    src.add_argument("--shm", action="store_true", help="read the live XRSim shm frame")
    src.add_argument("--image", help="JPEG/PNG frame (e.g. from GET /frame)")
    ap.add_argument(
        "--yaw", type=float, default=0.0, help="head yaw, degrees, > 0 = left"
    )
    ap.add_argument(
        "--pitch", type=float, default=0.0, help="head pitch, degrees, > 0 = up"
    )
    ap.add_argument(
        "--head-y", type=float, default=1.7, help="head height (XRSim default 1.7)"
    )
    ap.add_argument(
        "--profile", default="Meta Quest 3", help="XRSim device profile of the frame"
    )
    ap.add_argument("--facts", default=os.path.join(here, "scene_facts.json"))
    args = ap.parse_args()

    with open(args.facts) as f:
        facts = json.load(f)
    by_profile = facts["frame"].get("fov_deg_by_profile", {})
    if args.profile not in by_profile:
        ap.error(
            f"no frame FOV for profile {args.profile!r}; known: {sorted(by_profile)}"
        )
    facts["frame"]["fov_deg"] = by_profile[args.profile]
    try:
        if args.shm:
            w, h, px, counter = load_shm(
                os.environ.get("XRSIM_FRAME_SHM_NAME", "xrsim_compositor_frame")
            )
        else:
            w, h, px, counter = load_image(args.image)
    except (OSError, ValueError, subprocess.CalledProcessError) as e:
        print(f"check_frame: {e}", file=sys.stderr)
        return 1
    img = (w, h, px)
    head = [0.0, args.head_y, 0.0]
    checks = []

    def check(name: str, ok: bool, **detail) -> None:
        checks.append({"name": name, "ok": bool(ok), **detail})

    if abs(args.pitch) < 20:
        sky = window_match(img, 0.5, 0.04, facts["background"]["rgb"], 0.03)
        floor = window_match(img, 0.5, 0.96, facts["room"]["floor"]["rgb"], 0.03)
        check("background_at_top", sky > 0.6, fraction=round(sky, 2))
        check("floor_at_bottom", floor > 0.6, fraction=round(floor, 2))
    for obj in facts["objects"]:
        p = project(facts, args.yaw, args.pitch, head, obj["position"])
        if p is None or not (0.04 < p[0] < 0.96 and 0.04 < p[1] < 0.96):
            continue
        frac = window_match(img, p[0], p[1], obj["rgb"], 0.02)
        check(
            f"{obj['name']}_visible",
            frac > 0.5,
            at=[round(p[0], 3), round(p[1], 3)],
            fraction=round(frac, 2),
        )
    wall = facts["room"]["walls"][0]
    p = project(facts, args.yaw, args.pitch, head, [0.0, 1.2, -3.99])
    if p and 0.04 < p[0] < 0.96 and 0.04 < p[1] < 0.96:
        frac = window_match(img, p[0], p[1], wall["rgb"], 0.02)
        check(
            "FrontWall_visible",
            frac > 0.5,
            at=[round(p[0], 3), round(p[1], 3)],
            fraction=round(frac, 2),
        )
    report = {
        "frame": {"width": w, "height": h, "counter": counter},
        "pose": {"yaw_deg": args.yaw, "pitch_deg": args.pitch, "head_y": args.head_y},
        "profile": args.profile,
        "ok": bool(checks) and all(c["ok"] for c in checks),
        "checks": checks,
    }
    print(json.dumps(report))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
