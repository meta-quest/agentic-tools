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

# Creates a Godot 4 OpenXR game from a template of this skill, with the controller models XR
# Simulator ships (from $XRSIM_DIR/models/controllers; without them the template draws boxes).
#
# usage: new_project.sh DIR [--template vr_starter|xrsim_test_scene]

set -euo pipefail

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DIR=""
TEMPLATE=vr_starter
while [[ $# -gt 0 ]]; do
  case "$1" in
    --template) TEMPLATE="$2"; shift 2 ;;
    -h | --help) sed -n '16,19p' "$0"; exit 0 ;;
    -*) echo "new_project: unknown option $1" >&2; exit 2 ;;
    *) DIR="$1"; shift ;;
  esac
done
[[ -n "$DIR" ]] || { echo "usage: new_project.sh DIR [--template vr_starter|xrsim_test_scene]" >&2; exit 2; }
[[ -d "$SKILL_DIR/assets/$TEMPLATE" ]] || { echo "new_project: no template $TEMPLATE" >&2; exit 2; }
[[ -e "$DIR" ]] && { echo "new_project: $DIR already exists" >&2; exit 1; }

cp -r "$SKILL_DIR/assets/$TEMPLATE" "$DIR"
models="${XRSIM_DIR:-}/models/controllers"
if [[ -n "${XRSIM_DIR:-}" ]] && compgen -G "$models/*.glb" >/dev/null; then
  mkdir -p "$DIR/controllers"
  cp "$models"/*.glb "$DIR/controllers/"
  # Loaded at runtime, so the editor must not import them.
  : >"$DIR/controllers/.gdignore"
else
  echo "new_project: no controller models in \$XRSIM_DIR/models/controllers; the game draws boxes" >&2
fi
echo "new_project: created $DIR from $TEMPLATE"
