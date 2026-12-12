#!/usr/bin/env bash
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

# Runs this skill's XR Simulator test scene once and checks what the simulated view shows against the
# scene's known layout: proof that Godot, XR Simulator, the XR Operator layer and Web XRSim work
# together on this machine. Takes about a minute (the first run imports the project). Leaves the
# result in ~/.xrsim/selftest.json, a frame in ~/.xrsim/selftest.jpg and the log in
# ~/.xrsim/selftest.log. Needs ~/.xrsim/env.sh (setup_vm.sh) and Godot (install_godot.sh).
#
# usage: selftest.sh

set -euo pipefail

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
STATE="$HOME/.xrsim"
[[ -f "$STATE/env.sh" ]] || { echo "selftest: no ~/.xrsim/env.sh; run the XR Simulator VM setup first" >&2; exit 1; }
# shellcheck disable=SC1091
source "$STATE/env.sh"
[[ -x "$GODOT" ]] || { echo "selftest: no Godot at $GODOT; run install_godot.sh" >&2; exit 1; }

export XRSIM_RUN_DIR="$STATE/selftest"
SCENE="$HOME/.local/share/xrsim/selftest_scene"
LOG="$STATE/selftest.log"
rm -rf "$SCENE"
rm -f "$STATE/selftest.jpg"
cp -r "$SKILL_DIR/assets/xrsim_test_scene" "$SCENE"
echo "selftest: running the XR Simulator test scene (the first run imports the project, ~1 min)" >&2
"$SKILL_DIR/scripts/run_on_xrsim.sh" start "$SCENE" --eye-scale 0.5 --timeout 300 >"$LOG" 2>&1 ||
  { echo "selftest: the scene did not start; see $LOG" >&2; exit 1; }
sleep 5
web=0
[[ -f "${XRSIM_WEB_PY:-}" ]] &&
  python3 "$XRSIM_WEB_PY" frame --output "$STATE/selftest.jpg" --overwrite >>"$LOG" 2>&1 || web=1
ok=0
python3 "$SCENE/check_frame.py" --shm --yaw 0 >"$STATE/selftest.json" 2>>"$LOG" || ok=$?
"$SKILL_DIR/scripts/run_on_xrsim.sh" stop >>"$LOG" 2>&1 || true
if [[ "$ok" != 0 ]]; then
  echo "selftest: FAILED; see $LOG and $STATE/selftest.json" >&2
  exit "$ok"
fi
if [[ "$web" != 0 ]]; then
  echo "selftest: FAILED; XR Simulator rendered the test scene, but Web XRSim returned no frame (see $LOG)" >&2
  exit 1
fi
echo "selftest: OK, XR Simulator rendered the test scene as expected (frame: $STATE/selftest.jpg)" >&2
