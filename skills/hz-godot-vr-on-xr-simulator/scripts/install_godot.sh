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

# Installs the stock Godot editor for Linux under $HOME (~/.local/share/xrsim/godot/<version>),
# linked as ~/.local/bin/godot, where run_on_xrsim.sh and ~/.xrsim/env.sh look for it. The
# download is checked against the release's SHA512-SUMS.txt. Safe to rerun.
#
# usage: install_godot.sh [--godot-bin PATH]
#   --godot-bin  copy this Godot 4 editor binary instead of downloading (env GODOT_BIN), e.g.
#                where GitHub is unreachable.
# Environment: XRSIM_GODOT_VERSION (default 4.7.2), XRSIM_GODOT_RELEASE_URL (default the GitHub
# release of that version).

set -euo pipefail

GODOT_VERSION="${XRSIM_GODOT_VERSION:-4.7.2}"
GODOT_RELEASE="${XRSIM_GODOT_RELEASE_URL:-https://github.com/godotengine/godot/releases/download/${GODOT_VERSION}-stable}"
GODOT_ZIP="Godot_v${GODOT_VERSION}-stable_linux.x86_64.zip"
GODOT_BIN_SRC="${GODOT_BIN:-}"
while [[ $# -gt 0 ]]; do
  case "$1" in
    --godot-bin) GODOT_BIN_SRC="$2"; shift 2 ;;
    -h | --help) sed -n '16,24p' "$0"; exit 0 ;;
    *) echo "install_godot: unknown option $1" >&2; exit 2 ;;
  esac
done

say() { echo "install_godot: $*" >&2; }
GODOT_DIR="$HOME/.local/share/xrsim/godot/$GODOT_VERSION"
GODOT="$GODOT_DIR/godot"
mkdir -p "$GODOT_DIR" "$HOME/.local/bin"

if [[ -n "$GODOT_BIN_SRC" ]]; then
  [[ -x "$GODOT_BIN_SRC" ]] || { say "ERROR: $GODOT_BIN_SRC is not executable"; exit 1; }
  if ! cmp -s "$GODOT_BIN_SRC" "$GODOT" 2>/dev/null; then
    cp "$GODOT_BIN_SRC" "$GODOT.tmp" && chmod 755 "$GODOT.tmp" && mv "$GODOT.tmp" "$GODOT"
  fi
  echo "override:$GODOT_BIN_SRC" >"$GODOT_DIR/SOURCE"
  say "copied Godot from $GODOT_BIN_SRC"
elif [[ -x "$GODOT" ]]; then
  say "Godot $GODOT_VERSION present"
else
  dl=
  rc=
  for sig in 1 2 3 13 15; do eval "trap 'exit $((sig + 128))' $sig"; done
  trap 'rc=$?; set +e; rm -rf "$dl"; exit $rc' EXIT
  dl="$(mktemp -d "$GODOT_DIR/.download-XXXXXX")" || exit 1
  say "downloading $GODOT_RELEASE/$GODOT_ZIP"
  if ! curl -fsSL --retry 2 --connect-timeout 20 --max-time 900 -o "$dl/$GODOT_ZIP" "$GODOT_RELEASE/$GODOT_ZIP" ||
    ! curl -fsSL --retry 2 --connect-timeout 20 --max-time 120 -o "$dl/SHA512-SUMS.txt" "$GODOT_RELEASE/SHA512-SUMS.txt"; then
    say "ERROR: could not download Godot $GODOT_VERSION; rerun with --godot-bin /path/to/godot"
    exit 1
  fi
  want="$(awk -v f="$GODOT_ZIP" '$2 == f || $2 == "*"f {print $1}' "$dl/SHA512-SUMS.txt")"
  got="$(sha512sum "$dl/$GODOT_ZIP" | awk '{print $1}')"
  [[ -n "$want" && "$want" == "$got" ]] ||
    { say "ERROR: SHA512 mismatch for $GODOT_ZIP (want ${want:-<missing>}, got $got)"; exit 1; }
  python3 -c 'import sys,zipfile; zipfile.ZipFile(sys.argv[1]).extractall(sys.argv[2])' "$dl/$GODOT_ZIP" "$dl/x"
  bin="$(find "$dl/x" -maxdepth 2 -type f -name 'Godot_v*linux.x86_64' | head -1)"
  [[ -n "$bin" ]] || { say "ERROR: no Godot binary in $GODOT_ZIP"; exit 1; }
  chmod 755 "$bin" && mv "$bin" "$GODOT"
  echo "download:$GODOT_RELEASE/$GODOT_ZIP sha512:$got" >"$GODOT_DIR/SOURCE"
  say "installed Godot $GODOT_VERSION (SHA512 verified)"
fi
ln -sfn "$GODOT" "$HOME/.local/bin/godot"
echo "$GODOT"
