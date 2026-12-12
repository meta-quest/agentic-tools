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

# Installs Meta XR Simulator for Linux with the Web XRSim browser viewer for the current user
# and prints the install directory. Uses
# `metavr tools install xrsim` when metavr can install it, else downloads the package's public
# build, checks it against the published SHA-256 and unpacks it to the same place:
# ~/.local/share/metavr/tools/xrsim/opt/meta/xr-simulator. Needs no root, and the install survives
# a VM restart when $HOME is on persistent storage. Safe to rerun: an existing install is kept unless --force.
#
# usage: install_xrsim.sh [--force] [--system]
#   --force   reinstall even when an install exists.
#   --system  also install the package system-wide with `sudo apt-get install`, which installs its
#             Ubuntu dependencies (Mesa's Vulkan drivers, Xvfb) and registers XR Simulator as the
#             system's OpenXR runtime. Ephemeral VM images may discard system packages.
set -euo pipefail

APP_ID=28665730426423000
INFO_URL="https://www.oculus.com/binary-info/$APP_ID/latest/"
DEST="${XDG_DATA_HOME:-$HOME/.local/share}/metavr/tools/xrsim"
FORCE=0
SYSTEM=0
while [[ $# -gt 0 ]]; do
  case "$1" in
    --force) FORCE=1; shift ;;
    --system) SYSTEM=1; shift ;;
    -h | --help) sed -n '16,27p' "$0"; exit 0 ;;
    *) echo "install_xrsim: unknown option $1" >&2; exit 2 ;;
  esac
done

say() { echo "install_xrsim: $*" >&2; }
# Prints the user install: metavr's tools dir is ~/.local/share/metavr/tools, or its config dir's
# tools/ on machines that still use that older location.
find_install() {
  local d
  for d in "$DEST" "${METAVR_CONFIG_DIR:+$METAVR_CONFIG_DIR/tools/xrsim}" \
    "${XDG_CONFIG_HOME:-$HOME/.config}/metavr/tools/xrsim"; do
    [[ -n "$d" && -f "$d/opt/meta/xr-simulator/xrsim/SIMULATOR.so" ]] && { echo "$d/opt/meta/xr-simulator"; return 0; }
  done
  return 1
}

if [[ "$FORCE" == 0 && "$SYSTEM" == 0 ]] && found="$(find_install)"; then
  say "already installed ($(cat "$found/VERSION" 2>/dev/null || echo "unknown version"))"
  echo "$found"
  exit 0
fi

# metavr 1.11 and later unpack the package itself; older versions do not offer XR Simulator on Linux.
if [[ "$SYSTEM" == 0 ]] && command -v metavr >/dev/null; then
  force=()
  [[ "$FORCE" == 1 ]] && force=(--force)
  if metavr tools install xrsim "${force[@]+"${force[@]}"}" >&2 && found="$(find_install)"; then
    echo "$found"
    exit 0
  fi
  say "metavr could not install XR Simulator; downloading it directly"
fi

work=
rc=
for sig in 1 2 3 13 15; do eval "trap 'exit $((sig + 128))' $sig"; done
trap 'rc=$?; set +e; rm -rf "$work"; exit $rc' EXIT
work="$(mktemp -d)" || exit 1

curl -fsSL --proto '=https' "$INFO_URL" -o "$work/info.json" ||
  { say "no public build of XR Simulator for Linux to download ($INFO_URL)"; exit 1; }
mapfile -t fields < <(python3 -c '
import json, sys
info = json.load(open(sys.argv[1]))
for key in ("url", "sha256", "version"):
    print(info.get(key) or "-")
' "$work/info.json")
url="${fields[0]}" sha256="${fields[1]}" version="${fields[2]}"
[[ "$url" != - ]] || url="https://www.oculus.com/download_app/?id=$APP_ID"
say "downloading meta-xr-simulator $version"
curl -fsSL --proto '=https' "$url" -o "$work/package.zip"
if [[ "$sha256" == - ]]; then
  say "$INFO_URL publishes no SHA-256 for this build; not installing it unverified"
  exit 1
fi
echo "$sha256  $work/package.zip" | sha256sum -c --quiet ||
  { say "the download does not match the published SHA-256"; exit 1; }

# The zip holds one Debian package. Unpack its data archive (an ar member) as dpkg-deb -x would.
deb="$(python3 - "$work/package.zip" "$work" <<'PY'
import sys, zipfile
with zipfile.ZipFile(sys.argv[1]) as z:
    debs = [n for n in z.namelist() if n.endswith(".deb") and "/" not in n]
    if len(debs) != 1:
        sys.exit("expected one .deb in the download, found %d" % len(debs))
    print(z.extract(debs[0], sys.argv[2]))
PY
)"
rm -rf "$DEST.tmp"
mkdir -p "$DEST.tmp"
python3 - "$deb" "$DEST.tmp" <<'PY'
import io, sys, tarfile
if not hasattr(tarfile, "tar_filter"):
    sys.exit("this Python cannot keep an archive inside its destination (no tarfile extraction "
             "filters); use Python 3.12, or 3.8.17, 3.9.17, 3.10.12, 3.11.4 or later")
data = open(sys.argv[1], "rb").read()
assert data.startswith(b"!<arch>\n"), "not a Debian package"
pos = 8
while pos + 60 <= len(data):
    header = data[pos:pos + 60]
    name = header[:16].decode().strip().rstrip("/")
    size = int(header[48:58].decode().strip())
    body = data[pos + 60:pos + 60 + size]
    if name.startswith("data.tar"):
        with tarfile.open(fileobj=io.BytesIO(body)) as tar:
            tar.extractall(sys.argv[2], filter="tar")
        break
    pos += 60 + size + size % 2
else:
    sys.exit("the Debian package has no data archive")
PY
rm -rf "$DEST"
mv "$DEST.tmp" "$DEST"
say "installed meta-xr-simulator $version under $DEST"

if [[ "$SYSTEM" == 1 ]]; then
  command -v apt-get >/dev/null || { say "--system needs apt (Ubuntu 22.04+ or Debian 12+)"; exit 1; }
  as_root() { if [[ "$(id -u)" == 0 ]]; then "$@"; else sudo "$@"; fi; }
  as_root apt-get update -q
  as_root env DEBIAN_FRONTEND=noninteractive apt-get install -y -q "$deb"
  say "installed meta-xr-simulator $version system-wide under /opt/meta/xr-simulator"
fi
echo "$DEST/opt/meta/xr-simulator"
