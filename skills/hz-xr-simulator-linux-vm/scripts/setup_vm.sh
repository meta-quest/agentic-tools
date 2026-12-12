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

# Sets up a Linux host or VM without a GPU or display to run OpenXR apps on
# Meta XR Simulator with software Vulkan (lavapipe), Xvfb, Meta XR Operator, and Web XRSim.
# Writes ~/.xrsim/env.sh and installs user-managed files under $HOME. Safe to rerun.
#
# usage: setup_vm.sh [--xrsim-dir DIR] [--xr-operator-dir DIR] [--no-apt]
#                    [--verify]
#   --xrsim-dir        the XR Simulator install: the directory holding xrsim/SIMULATOR.so
#                      (default: $XRSIM_DIR, else where install_xrsim.sh and
#                      `metavr tools install xrsim` put it, else /opt/meta/xr-simulator).
#   --xr-operator-dir  the directory holding the XR Operator layer manifest (default:
#                      $XR_OPERATOR_DIR, else metavr's install from `metavr tools install
#                      xroperator`, else the copy the XR Simulator install carries). Without
#                      one, apps run without the layer.
#   --no-apt           do not unpack missing Xvfb/lavapipe packages under $HOME; use the
#                      system's, or the install's sys/.
#   --verify           start Xvfb once and check the Vulkan driver and the runtime; exits 1 if
#                      any fails.
# Afterwards: source ~/.xrsim/env.sh && xrsim_display

set -euo pipefail

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
XRSIM_DIR_ARG="${XRSIM_DIR:-}"
XROP_ARG="${XR_OPERATOR_DIR:-}"
USE_APT=1
VERIFY=0

while [[ $# -gt 0 ]]; do
  case "$1" in
    --xrsim-dir) XRSIM_DIR_ARG="$2"; shift 2 ;;
    --xr-operator-dir) XROP_ARG="$2"; shift 2 ;;
    --no-apt) USE_APT=0; shift ;;
    --verify) VERIFY=1; shift ;;
    -h | --help) sed -n '/^# Sets up a Linux host/,/^# Afterwards/p' "$0"; exit 0 ;;
    *) echo "setup_vm: unknown option $1" >&2; exit 2 ;;
  esac
done

XR="$HOME/.local/share/xrsim"
XRSIM_STATE="$HOME/.xrsim"
mkdir -p "$XR" "$HOME/.local/bin" "$XRSIM_STATE"
chmod 700 "$XRSIM_STATE"
WARNINGS=()

say() { echo "setup_vm: $*" >&2; }
warn() { say "WARNING: $*"; WARNINGS+=("$*"); }

# --- 1. XR Simulator ----------------------------------------------------------------------
# install_xrsim.sh and `metavr tools install xrsim` unpack the package into metavr's tools dir.
find_xrsim() {
  local d
  for d in "$XRSIM_DIR_ARG" "${XDG_DATA_HOME:-$HOME/.local/share}/metavr/tools/xrsim/opt/meta/xr-simulator" \
    "${METAVR_CONFIG_DIR:+$METAVR_CONFIG_DIR/tools/xrsim/opt/meta/xr-simulator}" \
    "${XDG_CONFIG_HOME:-$HOME/.config}/metavr/tools/xrsim/opt/meta/xr-simulator" /opt/meta/xr-simulator; do
    [[ -n "$d" && -f "$d/xrsim/SIMULATOR.so" ]] && { (cd "$d" && pwd -P); return 0; }
  done
  return 1
}
B="$(find_xrsim)" || {
  say "ERROR: no XR Simulator install found; run $SKILL_DIR/scripts/install_xrsim.sh first (or pass --xrsim-dir)"
  exit 1
}
say "XR Simulator: $B ($(cat "$B/VERSION" 2>/dev/null || echo "unknown version"))"

# --- 2. Xvfb + lavapipe + Vulkan loader ----------------------------------------------------
# The system's if complete; else the distro packages unpacked under $HOME without root (apt
# an ephemeral VM may discard system packages); else the install's sys/ (non-apt hosts).
SYS="$XR/sys"
HOME_ROOT="$SYS/root"
# Godot dlopens the X11 client libraries on the second line; SIMULATOR.so and the XR Operator
# layer link libatomic, which a minimal Ubuntu lacks.
GFX_PKGS=(xvfb x11-xkb-utils xkb-data mesa-vulkan-drivers libvulkan1 libegl1 libgles2 libgl1 libx11-xcb1 libxxf86vm1
  libx11-6 libxcursor1 libxrandr2 libxi6 libxinerama1 libxext6 libxkbcommon0 libfontconfig1
  libatomic1)
system_ok() {
  command -v Xvfb >/dev/null && [[ -x /usr/bin/xkbcomp ]] && compgen -G '/usr/share/vulkan/icd.d/lvp_icd*.json' >/dev/null || return 1
  local libs lib
  # Debian leaves sbin off normal users' PATH.
  libs="$(PATH="$PATH:/usr/sbin:/sbin" ldconfig -p 2>/dev/null)"
  for lib in libvulkan.so.1 libatomic.so.1 libXcursor.so.1 libXrandr.so.2 libXi.so.6 libXinerama.so.1 \
    libxkbcommon.so.0 libfontconfig.so.1; do
    [[ "$libs" == *"$lib "* ]] || return 1
  done
}
# Downloads the packages of GFX_PKGS the system lacks and unpacks them into $HOME_ROOT.
home_install() {
  local apt="$SYS/apt" stamp want pkgs d
  stamp="$HOME_ROOT/.packages"
  want="$(. /etc/os-release && echo "$ID-$VERSION_ID") ${GFX_PKGS[*]}"
  if [[ -x "$HOME_ROOT/usr/bin/Xvfb" && "$(cat "$stamp" 2>/dev/null)" == "$want" ]]; then
    return 0
  fi
  local o=(-q -o "Dir::State::Lists=$apt/lists" -o "Dir::Cache=$apt/cache" -o Debug::NoLocking=1
    -o "APT::Sandbox::User=$(id -un)")
  rm -rf "$apt/debs"
  mkdir -p "$apt/lists/partial" "$apt/cache/archives/partial" "$apt/debs"
  say "downloading ${GFX_PKGS[*]} (and missing dependencies) into $HOME_ROOT"
  apt-get "${o[@]}" update >"$apt/log" 2>&1 || return 1
  mapfile -t pkgs < <(apt-get "${o[@]}" -s install --no-install-recommends "${GFX_PKGS[@]}" 2>>"$apt/log" | awk '/^Inst /{print $2}')
  [[ ${#pkgs[@]} -gt 0 ]] || return 1
  (cd "$apt/debs" && apt-get "${o[@]}" download "${pkgs[@]}") >>"$apt/log" 2>&1 || return 1
  rm -rf "$HOME_ROOT.tmp"
  mkdir -p "$HOME_ROOT.tmp"
  for d in "$apt/debs"/*.deb; do
    dpkg-deb -x "$d" "$HOME_ROOT.tmp" || return 1
  done
  echo "$want" >"$HOME_ROOT.tmp/.packages"
  rm -rf "$HOME_ROOT"
  mv "$HOME_ROOT.tmp" "$HOME_ROOT"
  rm -rf "$apt/debs"
  say "unpacked ${#pkgs[@]} packages into $HOME_ROOT"
}
# Writes an ICD manifest whose library_path is absolute, so the loader finds the driver.
write_icd() {
  mkdir -p "$SYS/vulkan/icd.d"
  python3 - "$1" "$2" "$SYS/vulkan/icd.d/lvp_icd.json" <<'PY'
import glob, json, os, sys
icd_dir, lib_dir, dst = sys.argv[1:]
icd = json.load(open(sorted(glob.glob(os.path.join(icd_dir, "lvp_icd*.json")))[0]))
icd["ICD"]["library_path"] = os.path.join(lib_dir, os.path.basename(icd["ICD"]["library_path"]))
tmp = dst + ".tmp"
json.dump(icd, open(tmp, "w"), indent=2)
os.replace(tmp, dst)
PY
}
GFX=""
if system_ok; then
  GFX=system
elif [[ "$USE_APT" == 1 ]] && command -v apt-get >/dev/null && command -v dpkg-deb >/dev/null; then
  if home_install; then
    GFX=home
  else
    warn "could not unpack the graphics packages under $HOME (see $SYS/apt/log)"
  fi
fi
if [[ -z "$GFX" ]]; then
  [[ -d "$B/sys/lavapipe" && -d "$B/sys/xorg" ]] || {
    say "ERROR: no Xvfb and lavapipe: install them (sudo apt-get install xvfb mesa-vulkan-drivers), or rerun on a host with apt"
    exit 1
  }
  write_icd "$B/sys/lavapipe/share/vulkan/icd.d" "$B/sys/lavapipe/lib"
  GFX=bundle
fi
say "graphics stack: $GFX"
XKBCOMP_WRAPPER=""
EGL_DIRS=""
case "$GFX" in
  system)
    icds=(/usr/share/vulkan/icd.d/lvp_icd*.json)
    ICD="${icds[0]}"
    XVFB="$(command -v Xvfb)"
    XKB_DIR=""
    XORG_LIBS=""
    GFX_LIBS=""
    ;;
  home)
    HL="$HOME_ROOT/usr/lib/x86_64-linux-gnu"
    GFX_LIBS="$HL:$HOME_ROOT/lib/x86_64-linux-gnu"
    XORG_LIBS="$GFX_LIBS"
    if [[ -d "$HOME_ROOT/usr/share/vulkan/icd.d" ]]; then
      write_icd "$HOME_ROOT/usr/share/vulkan/icd.d" "$HL"
      ICD="$SYS/vulkan/icd.d/lvp_icd.json"
    else
      icds=(/usr/share/vulkan/icd.d/lvp_icd*.json)
      ICD="${icds[0]}"
    fi
    XVFB="$HOME_ROOT/usr/bin/Xvfb"
    [[ -x "$XVFB" ]] || XVFB="$(command -v Xvfb)"
    XKB_DIR=""
    [[ -d "$HOME_ROOT/usr/share/X11/xkb" ]] && XKB_DIR="$HOME_ROOT/usr/share/X11/xkb"
    [[ -d "$HOME_ROOT/usr/share/glvnd/egl_vendor.d" ]] && EGL_DIRS="$HOME_ROOT/usr/share/glvnd/egl_vendor.d:/usr/share/glvnd/egl_vendor.d"
    # Xvfb runs xkbcomp from its compiled-in /usr/bin, so a home-only xkbcomp needs a shim there.
    if [[ ! -x /usr/bin/xkbcomp && -x "$HOME_ROOT/usr/bin/xkbcomp" ]]; then
      XKBCOMP_WRAPPER="$SYS/xkbcomp"
      cat >"$XKBCOMP_WRAPPER" <<EOF
#!/bin/sh
LD_LIBRARY_PATH="$GFX_LIBS\${LD_LIBRARY_PATH:+:\$LD_LIBRARY_PATH}" exec "$HOME_ROOT/usr/bin/xkbcomp" "\$@"
EOF
      chmod 755 "$XKBCOMP_WRAPPER"
    fi
    ;;
  bundle)
    ICD="$SYS/vulkan/icd.d/lvp_icd.json"
    XVFB="$B/sys/xorg/usr/bin/Xvfb"
    XKB_DIR="$B/sys/xorg/usr/share/X11/xkb"
    XORG_LIBS="$B/sys/xorg/usr/lib64"
    # Godot and SIMULATOR.so also need libX11 & co. when the host has no X client libraries.
    GFX_LIBS="$B/sys/lavapipe/lib:$XORG_LIBS"
    ;;
esac

# --- 3. Runtime manifest, config without the desktop app, XR Operator layer -----------------
# XRSim resolves the config's relative data paths against the config's own directory, so the
# generated config goes in $RT/config next to links to the install's data (it may be read-only).
RT="$XR/runtime"
mkdir -p "$RT"
python3 - "$B" "$RT" <<'PY'
import json, os, sys
b, rt = sys.argv[1], sys.argv[2]

def write(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=2)
        f.write("\n")
    os.replace(tmp, path)

write(os.path.join(rt, "meta_openxr_simulator.json"),
      {"file_format_version": "1.0.0", "runtime": {"library_path": os.path.join(b, "xrsim", "SIMULATOR.so")}})

def drop_frontend(node):
    if isinstance(node, dict):
        return {k: drop_frontend(v) for k, v in node.items() if k != "frontend_addr"}
    return node

cfg_dir = os.path.join(b, "xrsim", "config")
out_dir = os.path.join(rt, "config")
os.makedirs(out_dir, exist_ok=True)
names = set(os.listdir(cfg_dir))
# Links to files an earlier install had and this one dropped.
for name in os.listdir(out_dir):
    if name not in names and os.path.islink(os.path.join(out_dir, name)):
        os.unlink(os.path.join(out_dir, name))
for name in names:
    link = os.path.join(out_dir, name)
    if os.path.lexists(link):
        os.unlink(link)
    os.symlink(os.path.join(cfg_dir, name), link)
cfg = drop_frontend(json.load(open(os.path.join(cfg_dir, "sim_core_configuration_standalone_rpc.json"))))
cfg["use_offscreen_mode"] = True
write(os.path.join(out_dir, "sim_core_configuration_vm.json"), cfg)
PY
CONFIG="$RT/config/sim_core_configuration_vm.json"
# XR Operator ships in its own package (`metavr tools install xroperator`); an XR Simulator install
# that still carries the layer (xr_operator/) is the fallback.
# Prints the Linux layer directory of metavr's XR Operator install, when it has one. The package's
# folder carries the version in released builds (meta-xr-operator-standalone-public-v207.0.1); like
# metavr, this takes the folder whose manifest was modified last.
metavr_xr_operator() {
  command -v metavr >/dev/null || return 1
  local info
  info="$(metavr --json tools info xroperator </dev/null 2>/dev/null)" || return 1
  python3 - "$info" <<'PY'
import glob, json, os, sys
try:
    path = json.loads(sys.argv[1]).get("install_path")
except (ValueError, AttributeError):
    sys.exit(1)
found = glob.glob(os.path.join(glob.escape(path), "meta-xr-operator-standalone-public*", "linux",
                               "XrApiLayer_*.json")) if path else []
if not found:
    sys.exit(1)
print(os.path.dirname(max(found, key=lambda m: (os.path.getmtime(m), m))))
PY
}
XROP="$XROP_ARG"
if [[ -n "$XROP" ]]; then
  [[ -d "$XROP" ]] || { say "ERROR: no XR Operator directory at $XROP (--xr-operator-dir or \$XR_OPERATOR_DIR)"; exit 1; }
else
  XROP="$(metavr_xr_operator)" || XROP=""
  if [[ -z "$XROP" && -d "$B/xr_operator" ]]; then
    XROP="$B/xr_operator"
    warn "no Meta XR Operator for Linux from metavr; using the copy XR Simulator carries ($XROP)"
  fi
fi
LAYER_NAME=""
if [[ -n "$XROP" ]]; then
  XROP="$(cd "$XROP" && pwd -P)"
  say "XR Operator: $XROP"
  # The layer manifest names the layer, XR_APILAYER_METAX_operator. Enabling a layer that is not
  # there makes every OpenXR app fail to start, so a directory without a readable one is an error.
  LAYER_JSON="$(compgen -G "$XROP/XrApiLayer_*.json" | sort | head -n 1 || true)"
  [[ -n "$LAYER_JSON" ]] || { say "ERROR: no XR Operator layer manifest (XrApiLayer_*.json) in $XROP"; exit 1; }
  LAYER_NAME="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["api_layer"]["name"])' "$LAYER_JSON" 2>/dev/null || true)"
  [[ -n "$LAYER_NAME" ]] || { say "ERROR: cannot read the layer name from $LAYER_JSON"; exit 1; }
  ln -sfn "$XROP" "$XRSIM_STATE/xr_operator"
else
  rm -f "$XRSIM_STATE/xr_operator"
  warn "no Meta XR Operator for Linux: apps run without its openxr_* MCP tools; install it with \`metavr tools install xroperator\` and rerun setup_vm.sh"
fi

# --- 4. Stable Web XRSim token, stale endpoint state ----------------------------------------
TOKEN_FILE="$XRSIM_STATE/web_token"
if [[ ! -s "$TOKEN_FILE" ]]; then
  (umask 077 && python3 -c 'import secrets; print(secrets.token_hex(16))' >"$TOKEN_FILE")
  say "generated a stable web token in $TOKEN_FILE"
fi
chmod 600 "$TOKEN_FILE"
SESSION="$XRSIM_STATE/web_session.json"
if [[ -f "$SESSION" ]]; then
  if ! python3 - "$SESSION" 2>/dev/null <<'PY'; then
import json, socket, sys
s = json.load(open(sys.argv[1]))
c = socket.socket(socket.AF_UNIX)
c.settimeout(1)
c.connect(s["unix_socket"])
PY
    say "removing stale endpoint discovery file (endpoint from a previous VM or run)"
    rm -f "$SESSION" "$XRSIM_STATE/web.sock"
  fi
fi

# --- 5. env.sh ----------------------------------------------------------------------------
PATH_ADD="$HOME/.local/bin"
# XR Operator's package has the MCP proxy next to the layer; XR Simulator packages that carry the
# layer have it in mcp/ (mcp_proxy).
if [[ -n "$XROP" && -x "$XROP/meta-xr-operator-mcp-proxy" ]]; then
  PATH_ADD="$PATH_ADD:$XROP"
elif [[ -n "$XROP" && -d "$B/mcp" ]]; then
  PATH_ADD="$PATH_ADD:$B/mcp"
fi
[[ "$GFX" == bundle ]] && PATH_ADD="$PATH_ADD:$B/sys/xorg/usr/bin"
ENV_FILE="$XRSIM_STATE/env.sh"
cat >"$ENV_FILE.tmp" <<EOF
# Generated by setup_vm.sh on $(date -u +%Y-%m-%dT%H:%M:%SZ); rerun it if XR Simulator moves.
export XR_RUNTIME_JSON="$RT/meta_openxr_simulator.json"
export META_XRSIM_CONFIG_JSON="$CONFIG"
export VK_ICD_FILENAMES="$ICD"
export GODOT="\${GODOT:-\$HOME/.local/bin/godot}"
export XRSIM_WEB_VIEWER=1
export XRSIM_WEB_TOKEN="\$(cat "$TOKEN_FILE" 2>/dev/null)"
export XRSIM_DIR="$B"
export XRSIM_WEB_PY="$SKILL_DIR/scripts/xrsim_web.py"
export XRSIM_XVFB="$XVFB"
export XRSIM_XVFB_XKB_DIR="$XKB_DIR"
export XRSIM_XORG_LIBS="$XORG_LIBS"
export XRSIM_GFX_LIBS="$GFX_LIBS"
export XRSIM_EGL_VENDOR_DIRS="$EGL_DIRS"
export XRSIM_XKBCOMP_WRAPPER="$XKBCOMP_WRAPPER"
case ":\$PATH:" in *":$PATH_ADD:"*) ;; *) export PATH="$PATH_ADD:\$PATH" ;; esac
EOF
if [[ -n "$LAYER_NAME" ]]; then
  cat >>"$ENV_FILE.tmp" <<EOF
# The XR Operator layer, while it is there: \`metavr tools update xroperator\` replaces its folder,
# and enabling a layer that is gone stops every OpenXR app from starting.
if [[ -f "$LAYER_JSON" ]]; then
  export XR_API_LAYER_PATH="$XROP"
  export XR_ENABLE_API_LAYERS="$LAYER_NAME"
else
  unset XR_API_LAYER_PATH XR_ENABLE_API_LAYERS
  echo "xrsim: the XR Operator layer is gone from $XROP; apps run without it until you rerun setup_vm.sh" >&2
fi
EOF
else
  echo "unset XR_API_LAYER_PATH XR_ENABLE_API_LAYERS" >>"$ENV_FILE.tmp"
fi
cat >>"$ENV_FILE.tmp" <<'EOF'

# Library paths for XRSim and the app. Only launchers apply them (in their own process): left
# in an interactive shell they would also redirect unrelated tools to these libraries.
xrsim_gfx_env() {
  [[ -n "$XRSIM_GFX_LIBS" ]] && export LD_LIBRARY_PATH="$XRSIM_GFX_LIBS${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
  [[ -n "$XRSIM_EGL_VENDOR_DIRS" ]] && export __EGL_VENDOR_LIBRARY_DIRS="$XRSIM_EGL_VENDOR_DIRS" \
    LIBGL_DRIVERS_PATH="${XRSIM_GFX_LIBS%%:*}/dri" GBM_BACKENDS_PATH="${XRSIM_GFX_LIBS%%:*}/gbm"
  return 0
}

# Puts the xkbcomp shim back in /usr/bin when a VM swap reset the root filesystem.
xrsim_xkbcomp() {
  [[ -z "$XRSIM_XKBCOMP_WRAPPER" || -x /usr/bin/xkbcomp ]] && return 0
  sudo -n install -m 755 "$XRSIM_XKBCOMP_WRAPPER" /usr/bin/xkbcomp 2>/dev/null && return 0
  echo "xrsim: Xvfb needs /usr/bin/xkbcomp; run: sudo install -m 755 $XRSIM_XKBCOMP_WRAPPER /usr/bin/xkbcomp" >&2
  return 1
}

# The private Xvfb's pid while it runs. The pid file survives a reboot, after which its pid can
# belong to another process, so the process must still be an Xvfb.
xrsim_xvfb_pid() {
  local pid
  pid="$(cat "$HOME/.xrsim/xvfb.pid" 2>/dev/null)" || return 1
  [[ "$(cat "/proc/$pid/comm" 2>/dev/null)" == Xvfb* ]] && echo "$pid"
}

# Starts (or reuses) a private Xvfb for XRSim and exports DISPLAY.
xrsim_display() {
  local pidf="$HOME/.xrsim/xvfb.pid" dispf="$HOME/.xrsim/xvfb.display" fifo_dir fifo d
  if xrsim_xvfb_pid >/dev/null && [[ -s "$dispf" ]]; then
    export DISPLAY=":$(cat "$dispf")"
    return 0
  fi
  xrsim_xkbcomp || return 1
  fifo_dir="$(mktemp -d "${TMPDIR:-/tmp}/xvfb.XXXXXX")" || return 1
  fifo="$fifo_dir/displayfd"
  mkfifo "$fifo" || { rm -rf "$fifo_dir"; return 1; }
  local args=(-displayfd 3 -screen 0 1280x720x24 -nolisten tcp -ac)
  [[ -n "$XRSIM_XVFB_XKB_DIR" ]] && args+=(-xkbdir "$XRSIM_XVFB_XKB_DIR")
  (LD_LIBRARY_PATH="${XRSIM_XORG_LIBS:+$XRSIM_XORG_LIBS:}${LD_LIBRARY_PATH:-}" \
    "$XRSIM_XVFB" "${args[@]}" 3>"$fifo" >"$HOME/.xrsim/xvfb.log" 2>&1 & echo $! >"$pidf")
  read -r -t 10 d <"$fifo" || true
  rm -rf "$fifo_dir"
  [[ -n "$d" ]] || { echo "xrsim_display: Xvfb did not start (see ~/.xrsim/xvfb.log)" >&2; return 1; }
  echo "$d" >"$dispf"
  export DISPLAY=":$d"
}
EOF
mv "$ENV_FILE.tmp" "$ENV_FILE"
chmod 644 "$ENV_FILE"
if [[ -n "$XKBCOMP_WRAPPER" ]]; then
  # shellcheck disable=SC1090
  (source "$ENV_FILE" && xrsim_xkbcomp) || warn "Xvfb cannot start until /usr/bin/xkbcomp exists (needs sudo once per VM boot)"
fi

# --- 7. Verify ----------------------------------------------------------------------------
VERIFY_FAILED=0
if [[ "$VERIFY" == 1 ]]; then
  # In a subshell, so env.sh and the test Xvfb stay out of this script. Each failed check is
  # reported, and any one fails the script.
  (
    # shellcheck disable=SC1090
    source "$ENV_FILE"
    ok=1
    had_xvfb=0
    xrsim_xvfb_pid >/dev/null && had_xvfb=1
    if xrsim_display; then
      say "Xvfb OK on DISPLAY=$DISPLAY"
      [[ "$had_xvfb" == 1 ]] || kill "$(xrsim_xvfb_pid)" 2>/dev/null
    else
      say "check failed: Xvfb did not start"
      ok=0
    fi
    if python3 -c 'import json,os,sys; p=json.load(open(os.environ["VK_ICD_FILENAMES"]))["ICD"]["library_path"]; sys.exit(0 if os.path.isabs(p) and os.path.exists(p) or not os.path.isabs(p) else 1)'; then
      say "Vulkan ICD $VK_ICD_FILENAMES OK"
    else
      say "check failed: the Vulkan ICD $VK_ICD_FILENAMES names a driver that does not exist"
      ok=0
    fi
    if [[ -f "$XR_RUNTIME_JSON" ]]; then
      say "XR runtime: $XR_RUNTIME_JSON"
    else
      say "check failed: no XR runtime manifest at $XR_RUNTIME_JSON"
      ok=0
    fi
    [[ "$ok" == 1 ]]
  ) || { VERIFY_FAILED=1; warn "verification failed"; }
fi

say "done. Next: source $ENV_FILE && xrsim_display"
for w in "${WARNINGS[@]+"${WARNINGS[@]}"}"; do say "warning: $w"; done
exit "$VERIFY_FAILED"
