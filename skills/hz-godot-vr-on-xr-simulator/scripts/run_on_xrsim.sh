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

# Run a Godot 4 OpenXR project on Meta XR Simulator (software Vulkan, Xvfb) with
# XRSim's Web XRSim endpoint and the XR Operator layer.
#
#   run_on_xrsim.sh start <project_dir> [options]
#   run_on_xrsim.sh restart [<project_dir>] [options]  (no args: reuse the last start)
#   run_on_xrsim.sh ensure            restart with the last start options unless already running
#   run_on_xrsim.sh stop | status | logs [-n N] [-f] [--errors]
#
# Options:
#   --device-profile NAME  XRSim device profile (default "Meta Quest 3")
#   --eye-scale S          runtime eye_resolution_scale 0.25..1 (default: 0.5 on <=4 CPUs,
#                          else unset = 1.0)
#   --cores LIST           taskset CPU list for Godot+XRSim, e.g. 0,1
#   --no-web               do not enable the Web XRSim endpoint
#   --timeout S            max seconds to wait for the app to come up (default 180)
#   --run-dir DIR          pid/log/config dir (default $XRSIM_RUN_DIR or ~/.xrsim/run)
#   --layer-dir DIR        XR Operator layer dir (default $XR_OPERATOR_LAYER_DIR, else
#                          $XR_API_LAYER_PATH, else ~/.xrsim/xr_operator)
#   --no-layer             run without XR Operator (no MCP tools)
#   --max-run S            kill the app after S seconds
#   --nice N               CPU priority for Godot+XRSim (default 10, so the agent stays responsive)
#   --max-fps N            cap the app's frame rate (default 30; 0 = uncapped)
#
# Host environment comes from $XRSIM_HOST_ENV, else ~/.xrsim/env.sh. It must provide
# GODOT, XR_RUNTIME_JSON, META_XRSIM_CONFIG_JSON and VK_ICD_FILENAMES.
#
# Exit codes: 0 ok; 1 failed (app stopped); 2 usage; 3 not running (status) or
# app running but the web endpoint did not answer (start).

set -uo pipefail

SELF="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/$(basename "${BASH_SOURCE[0]}")"
RUN_DIR="${XRSIM_RUN_DIR:-$HOME/.xrsim/run}"
MCP_URL="http://127.0.0.1:${AGENTICXR_MCP_PORT:-8720}"

die() {
  echo "run_on_xrsim: $*" >&2
  exit 1
}
usage() {
  sed -n '/^# Run a Godot/,/^$/p' "$SELF" | sed 's/^# \{0,1\}//' >&2
  exit 2
}
alive() { [ -n "${1:-}" ] && kill -0 "$1" 2>/dev/null; }
# Clock ticks after boot when process $1 started (field 22 of /proc/PID/stat), or nothing.
start_ticks() { sed 's/.*) //' "/proc/$1/stat" 2>/dev/null | cut -d' ' -f20; }
# Records pid $2 in $RUN_DIR/$1, with its start time.
writepid() {
  echo "$2" >"$RUN_DIR/$1"
  start_ticks "$2" >"$RUN_DIR/$1.start"
}
# The pid recorded in $RUN_DIR/$1, unless it now names another process: a pid file
# outlives its process (and reboots, as the run dir is in $HOME), and pids are reused.
readpid() {
  local pid recorded
  pid="$(cat "$RUN_DIR/$1" 2>/dev/null)" || return 1
  recorded="$(cat "$RUN_DIR/$1.start" 2>/dev/null)"
  [ -z "$recorded" ] || [ "$recorded" = "$(start_ticks "$pid")" ] || return 1
  echo "$pid"
}
session_file() { echo "${XRSIM_WEB_SESSION_FILE:-$HOME/.xrsim/web_session.json}"; }
shm_path() { echo "/dev/shm/${XRSIM_FRAME_SHM_NAME:-/xrsim_compositor_frame}" | tr -s /; }

# Prints "<width> <height> <counter> <inode>" of the XRSim shm frame, or nothing.
shm_info() {
  python3 - "$(shm_path)" <<'PY' 2>/dev/null
import os, struct, sys
with open(sys.argv[1], "rb") as f:
    w, h, c, _ = struct.unpack("<4I", f.read(16))
    print(w, h, c, os.fstat(f.fileno()).st_ino)
PY
}

# Relevant error lines (Godot errors + their "at:" line, script errors, XR Operator errors).
error_lines() {
  python3 - "$1" "${2:-12}" <<'PY'
import re, sys
path, limit = sys.argv[1], int(sys.argv[2])
want = re.compile(r"SCRIPT ERROR|Parse Error|^ERROR:|^USER ERROR|XRSIM_TEST openxr_failed|"
                  r"OpenXR was requested but failed|Failed to create XR instance|OpenXR: Failed|"
                  r"Unsupported rendering device|\[ERROR\]|X11 Display is not available|"
                  r"Can't open display|Your video card drivers")
noise = re.compile(r"leaked at exit|Unable to load fontconfig")
out, take_at = [], False
try:
    lines = open(path, errors="replace").read().splitlines()
except OSError:
    lines = []
for line in lines:
    clean = re.sub(r"\x1b\[[0-9;]*m", "", line).rstrip()
    if take_at and clean.lstrip().startswith("at:"):
        out.append(clean)
        take_at = False
        continue
    take_at = False
    if want.search(clean) and not noise.search(clean):
        out.append(clean)
        take_at = True
    if len(out) >= limit:
        break
print("\n".join(out))
PY
}

# Exits non-zero if the log shows a failure that will not fix itself.
fatal_in_log() {
  grep -aqE "SCRIPT ERROR: Parse Error|Failed to load script|XRSIM_TEST openxr_failed|OpenXR was requested but failed|Failed to create XR instance|Unsupported rendering device|X11 Display is not available" "$1"
}

display_usable() {
  local d="${1:-}"
  [ -n "$d" ] || return 1
  python3 - "$d" <<'PY' 2>/dev/null
import re, socket, sys
m = re.match(r"^[^:]*:(\d+)", sys.argv[1])
s = socket.socket(socket.AF_UNIX)
s.settimeout(2)
s.connect(f"/tmp/.X11-unix/X{m.group(1)}")
PY
}

start_xvfb() {
  local fifo="$RUN_DIR/xvfb.displayfd"
  local xkb=() xvfb="${XRSIM_XVFB:-Xvfb}"
  [ -n "${XRSIM_XVFB_XKB_DIR:-}" ] && xkb=(-xkbdir "$XRSIM_XVFB_XKB_DIR")
  command -v "$xvfb" >/dev/null || die "DISPLAY is unusable and Xvfb is not on PATH"
  if declare -F xrsim_xkbcomp >/dev/null; then
    xrsim_xkbcomp || die "Xvfb cannot start without /usr/bin/xkbcomp"
  fi
  rm -f "$fifo"
  mkfifo "$fifo"
  LD_LIBRARY_PATH="${XRSIM_XORG_LIBS:+$XRSIM_XORG_LIBS:}${LD_LIBRARY_PATH:-}" \
    setsid "$xvfb" -displayfd 3 "${xkb[@]}" -screen 0 1280x720x24 -nolisten tcp \
    3>"$fifo" >"$RUN_DIR/xvfb.log" 2>&1 </dev/null &
  writepid xvfb.pid $!
  local num
  num="$(timeout 20 head -n1 "$fifo")"
  rm -f "$fifo"
  [ -n "$num" ] || die "Xvfb did not report a display; see $RUN_DIR/xvfb.log"
  echo ":$num" >"$RUN_DIR/xvfb.display"
  export DISPLAY=":$num"
}

load_host_env() {
  local env_file="${XRSIM_HOST_ENV:-$HOME/.xrsim/env.sh}"
  if [ -f "$env_file" ]; then
    # shellcheck disable=SC1090
    source "$env_file"
  else
    echo "run_on_xrsim: warning: no host env ($env_file); using the current environment" >&2
  fi
  if declare -F xrsim_gfx_env >/dev/null; then
    xrsim_gfx_env
  fi
  if [ -z "${GODOT:-}" ] || [ ! -x "$GODOT" ]; then
    die "GODOT is not set to an executable (host env: $env_file)"
  fi
  [ -f "${XR_RUNTIME_JSON:-}" ] || die "XR_RUNTIME_JSON is not set to an XRSim runtime manifest"
  [ -f "${META_XRSIM_CONFIG_JSON:-}" ] || die "META_XRSIM_CONFIG_JSON is not set to an XRSim config"
  [ -n "${VK_ICD_FILENAMES:-}" ] || echo "run_on_xrsim: warning: VK_ICD_FILENAMES unset (no lavapipe?)" >&2
}

write_persistent_data() {
  local dir="$RUN_DIR/config/MetaXR/MetaXrSimulator"
  rm -rf "$RUN_DIR/config"
  mkdir -p "$dir"
  python3 - "$dir/persistent_data.json" "$DEVICE_PROFILE" "$EYE_SCALE" <<'PY'
import json, sys
data = {"device_profile": sys.argv[2]}
if sys.argv[3]:
    data["eye_resolution_scale"] = float(sys.argv[3])
json.dump(data, open(sys.argv[1], "w"))
PY
}

ensure_token() {
  if [ -n "${XRSIM_WEB_TOKEN:-}" ]; then
    return
  fi
  if [ ! -s "$RUN_DIR/token" ]; then
    (umask 077 && python3 -c 'import secrets; print(secrets.token_hex(16))' >"$RUN_DIR/token")
  fi
  XRSIM_WEB_TOKEN="$(cat "$RUN_DIR/token")"
  export XRSIM_WEB_TOKEN
}

# Prints the page URL once the discovery file names $1 and GET /hello answers 200.
web_url() {
  python3 - "$(session_file)" "$1" <<'PY' 2>/dev/null
import json, sys, urllib.request
s = json.load(open(sys.argv[1]))
if int(s.get("pid", -1)) != int(sys.argv[2]):
    sys.exit(1)
base = "http://127.0.0.1:%d" % int(s["port"])
req = urllib.request.Request(base + "/hello?page_protocol=1", headers={"X-XRSim-Token": s["token"]})
with urllib.request.urlopen(req, timeout=3) as r:
    if r.status != 200:
        sys.exit(1)
print("%s/#token=%s" % (base, s["token"]))
PY
}

port_busy() {
  python3 - "$1" <<'PY' 2>/dev/null
import socket, sys
s = socket.socket()
s.settimeout(1)
sys.exit(0 if s.connect_ex(("127.0.0.1", int(sys.argv[1]))) == 0 else 1)
PY
}

cmd_start() {
  local project="" no_web=0 timeout_s=180 cores="" no_layer=0 max_run=""
  local nice_level="${XRSIM_NICE:-10}" max_fps="${XRSIM_MAX_FPS:-30}"
  local layer_dir=""
  DEVICE_PROFILE="Meta Quest 3"
  EYE_SCALE="auto"
  local -a saved_args=()
  while [ $# -gt 0 ]; do
    case "$1" in
      --no-web | --no-layer) saved_args+=("$1") ;;
      --run-dir) ;;
      -*) saved_args+=("$1" "${2:-}") ;;
    esac
    case "$1" in
      --device-profile) DEVICE_PROFILE="${2:?}"; shift 2 ;;
      --eye-scale) EYE_SCALE="${2:?}"; shift 2 ;;
      --cores) cores="${2:?}"; shift 2 ;;
      --no-web) no_web=1; shift ;;
      --timeout) timeout_s="${2:?}"; shift 2 ;;
      --run-dir) shift 2 ;;
      --layer-dir) layer_dir="${2:?}"; shift 2 ;;
      --no-layer) no_layer=1; shift ;;
      --max-run) max_run="${2:?}"; shift 2 ;;
      --nice) nice_level="${2:?}"; shift 2 ;;
      --max-fps) max_fps="${2:?}"; shift 2 ;;
      -h | --help) usage ;;
      -*) echo "run_on_xrsim: unknown option $1" >&2; usage ;;
      *) [ -z "$project" ] || usage; project="$1"; shift ;;
    esac
  done
  [ -n "$project" ] || usage
  [ -f "$project/project.godot" ] || die "$project has no project.godot"
  project="$(cd "$project" && pwd)"
  if [ "$EYE_SCALE" = "auto" ]; then
    EYE_SCALE=""
    [ "$(nproc)" -le 4 ] && EYE_SCALE="0.5"
  fi
  if [ -n "$EYE_SCALE" ]; then
    python3 -c "import sys; v=float(sys.argv[1]); sys.exit(0 if 0.25 <= v <= 1.0 else 1)" "$EYE_SCALE" ||
      die "--eye-scale must be a number in [0.25, 1.0]"
  fi

  mkdir -p "$RUN_DIR"
  chmod 700 "$RUN_DIR"
  if alive "$(readpid godot.pid)"; then
    die "already running (pid $(readpid godot.pid)); use: $0 restart"
  fi
  printf '%s\n' "$project" "${saved_args[@]}" >"$RUN_DIR/start_args"
  echo "$project" >"$RUN_DIR/project"
  echo "$no_layer" >"$RUN_DIR/no_layer"
  load_host_env

  local -a layer_env=() unset_env=(-u XRSIM_WEB_VIEWER)
  if [ "$no_layer" = 0 ]; then
    [ -n "$layer_dir" ] || layer_dir="${XR_OPERATOR_LAYER_DIR:-${XR_API_LAYER_PATH:-$HOME/.xrsim/xr_operator}}"
    compgen -G "$layer_dir/*.json" >/dev/null || die "no XR Operator layer manifest in $layer_dir (install it with \`metavr tools install xroperator\` and rerun setup_vm.sh, or use --layer-dir or --no-layer)"
    if port_busy "${AGENTICXR_MCP_PORT:-8720}"; then
      die "127.0.0.1:${AGENTICXR_MCP_PORT:-8720} is in use, so this game's XR Operator cannot serve there. Stop the app on that port, or run this game with its own AGENTICXR_MCP_PORT and run dir (SKILL.md, \"Two games at once\")."
    fi
    layer_env=(XR_API_LAYER_PATH="$layer_dir" XR_ENABLE_API_LAYERS="${XR_ENABLE_API_LAYERS:-XR_APILAYER_METAX_agentic}")
  else
    unset_env+=(-u XR_ENABLE_API_LAYERS)
  fi

  local -a web_env=()
  if [ "$no_web" = 0 ]; then
    ensure_token
    # ensure_token exported XRSIM_WEB_TOKEN; the app inherits it, keeping it off command lines.
    web_env=(XRSIM_WEB_VIEWER=1)
  fi

  rm -f "$RUN_DIR/xvfb.pid" "$RUN_DIR/xvfb.display"
  if ! display_usable "${DISPLAY:-}"; then
    start_xvfb
  fi

  write_persistent_data

  if [ ! -d "$project/.godot" ]; then
    echo "run_on_xrsim: importing $project (first run)"
    if ! timeout 600 "$GODOT" --headless --xr-mode off --path "$project" --import >"$RUN_DIR/import.log" 2>&1; then
      error_lines "$RUN_DIR/import.log" >&2
      cmd_stop >/dev/null
      die "godot --import failed; see $RUN_DIR/import.log"
    fi
    if fatal_in_log "$RUN_DIR/import.log"; then
      error_lines "$RUN_DIR/import.log" >&2
      cmd_stop >/dev/null
      die "the project has script errors (found while importing; see $RUN_DIR/import.log)"
    fi
  fi

  local -a pin=()
  [ -n "$cores" ] && pin=(taskset -c "$cores")
  local log="$RUN_DIR/godot.log"
  (
    cd "$project" || exit 1
    # Under memory pressure the kernel kills the game before the agent (raising it needs no privilege).
    echo 500 >/proc/self/oom_score_adj 2>/dev/null
    exec setsid env "${unset_env[@]}" XDG_CONFIG_HOME="$RUN_DIR/config" "${layer_env[@]}" "${web_env[@]}" \
      nice -n "$nice_level" "${pin[@]}" "$GODOT" --path "$project" --display-driver x11 --rendering-driver vulkan \
      --rendering-method mobile --xr-mode on --audio-driver Dummy --max-fps "$max_fps"
  ) >"$log" 2>&1 </dev/null &
  local pid=$!
  writepid godot.pid "$pid"
  date +%s >"$RUN_DIR/started_at"
  if [ -n "$max_run" ]; then
    # shellcheck disable=SC2016
    setsid bash -c 'sleep "$1"; kill -TERM "$2" 2>/dev/null' _ "$max_run" "$pid" >/dev/null 2>&1 </dev/null &
    writepid watchdog.pid $!
  fi

  local deadline=$(($(date +%s) + timeout_s)) ready="" last_counter="" info
  while [ "$(date +%s)" -lt "$deadline" ]; do
    if ! alive "$pid"; then
      local errs
      errs="$(error_lines "$log")"
      if [ -n "$errs" ]; then echo "$errs"; else tail -n 15 "$log"; fi >&2
      cmd_stop >/dev/null
      die "Godot exited during startup; see $log"
    fi
    if fatal_in_log "$log"; then
      error_lines "$log" >&2
      cmd_stop >/dev/null
      die "startup failed; see $log"
    fi
    if grep -aq "XRSIM_TEST ready" "$log"; then
      ready="ready line"
      break
    fi
    # Only trust the shm counter once our process maps it: another app's frames also advance.
    info=""
    grep -qF "$(shm_path)" "/proc/$pid/maps" 2>/dev/null && info="$(shm_info)"
    if [ -n "$info" ]; then
      local counter
      counter="$(echo "$info" | awk '{print $3}')"
      if [ -n "$last_counter" ] && [ "$counter" -gt "$last_counter" ]; then
        ready="frames advancing"
        break
      fi
      last_counter="$counter"
    fi
    sleep 0.5
  done
  if [ -z "$ready" ]; then
    error_lines "$log" >&2
    cmd_stop >/dev/null
    die "app did not come up within ${timeout_s}s; see $log"
  fi

  echo "run_on_xrsim: running pid $pid ($ready) project=$project"
  echo "  log:      $log"
  echo "  display:  $DISPLAY"
  echo "  profile:  $DEVICE_PROFILE  eye_scale=${EYE_SCALE:-1.0}  cores=${cores:-all}  nice=$nice_level  max_fps=$max_fps"
  [ "$no_layer" = 0 ] && echo "  mcp:      $MCP_URL/mcp (XR Operator)"
  rm -f "$RUN_DIR/page_url"
  if [ "$no_web" = 0 ]; then
    # The endpoint starts with the XR instance, so it is up by the time frames flow.
    local url="" web_deadline=$(($(date +%s) + ${XRSIM_WEB_WAIT_S:-20}))
    while [ "$(date +%s)" -lt "$web_deadline" ] && alive "$pid"; do
      url="$(web_url "$pid")" && break
      url=""
      sleep 0.5
    done
    if [ -z "$url" ]; then
      echo "run_on_xrsim: warning: the app runs but the Web XRSim endpoint did not answer" \
        "(no $(session_file) for pid $pid, or GET /hello failed). Does this XRSim runtime" \
        "include Web XRSim? Use --no-web to skip." >&2
      exit 3
    fi
    echo "$url" >"$RUN_DIR/page_url"
    echo "  page:     $url"
  fi
  local errs
  errs="$(error_lines "$log" 5)"
  [ -n "$errs" ] && printf 'run_on_xrsim: errors so far:\n%s\n' "$errs" >&2
  return 0
}

cmd_stop() {
  local pid
  pid="$(readpid godot.pid)"
  if alive "$pid"; then
    if [ "$(cat "$RUN_DIR/no_layer" 2>/dev/null)" = 0 ] && port_busy "${AGENTICXR_MCP_PORT:-8720}"; then
      # Ask the app to end its session so it can quit cleanly; falls back to signals.
      timeout 3 python3 "$(dirname "$SELF")/xr_operator_mcp.py" --url "$MCP_URL" --timeout 2 \
        call openxr_exit_session '{}' >/dev/null 2>&1
      for _ in $(seq 1 8); do alive "$pid" || break; sleep 0.5; done
    fi
    if alive "$pid"; then
      kill -TERM -- "-$pid" 2>/dev/null || kill -TERM "$pid" 2>/dev/null
      for _ in $(seq 1 20); do alive "$pid" || break; sleep 0.25; done
    fi
    alive "$pid" && kill -KILL -- "-$pid" 2>/dev/null
    # Helpers the game started (ffmpeg) share its process group.
    kill -TERM -- "-$pid" 2>/dev/null
    echo "run_on_xrsim: stopped pid $pid"
  else
    echo "run_on_xrsim: not running"
  fi
  local wd
  wd="$(readpid watchdog.pid)"
  alive "$wd" && kill -TERM -- "-$wd" 2>/dev/null
  local xvfb
  xvfb="$(readpid xvfb.pid)"
  if alive "$xvfb"; then
    kill -TERM "$xvfb" 2>/dev/null
    echo "run_on_xrsim: stopped Xvfb $(cat "$RUN_DIR/xvfb.display" 2>/dev/null)"
  fi
  # The discovery file of a game that has exited is stale too.
  local recorded
  recorded="$(cat "$RUN_DIR/godot.pid" 2>/dev/null)"
  if [ -n "$recorded" ] && [ -f "$(session_file)" ] &&
    python3 -c 'import json,sys; sys.exit(0 if json.load(open(sys.argv[1])).get("pid")==int(sys.argv[2]) else 1)' \
      "$(session_file)" "$recorded" 2>/dev/null; then
    rm -f "$(session_file)"
  fi
  rm -f "$RUN_DIR"/{godot,watchdog,xvfb}.pid{,.start} "$RUN_DIR/xvfb.display" "$RUN_DIR/page_url"
  return 0
}

# "<app RSS> MB app, <helpers RSS> MB Xvfb/ffmpeg, <MemAvailable> MB free of <MemTotal> MB".
mem_summary() {
  python3 - "$1" "$(readpid xvfb.pid)" <<'PY'
import os
import sys


def rss_mb(pid):
    try:
        for line in open(f"/proc/{pid}/status"):
            if line.startswith("VmRSS:"):
                return int(line.split()[1]) / 1024
    except (OSError, ValueError):
        pass
    return 0.0


def children(pid):
    out = []
    try:
        for task in os.listdir(f"/proc/{pid}/task"):
            out += open(f"/proc/{pid}/task/{task}/children").read().split()
    except OSError:
        pass
    return out


app = sys.argv[1]
others = children(app) + [p for p in sys.argv[2:] if p]
mem = {}
for line in open("/proc/meminfo"):
    k, v = line.split(":", 1)
    mem[k] = int(v.split()[0]) / 1024
print(f"{rss_mb(app):.0f} MB app, {sum(rss_mb(p) for p in others):.0f} MB Xvfb/ffmpeg, "
      f"{mem.get('MemAvailable', 0):.0f} MB free of {mem.get('MemTotal', 0):.0f} MB")
PY
}

cmd_status() {
  local pid
  pid="$(readpid godot.pid)"
  if ! alive "$pid"; then
    echo "not running (run dir $RUN_DIR)"
    return 3
  fi
  local started project a b
  started="$(cat "$RUN_DIR/started_at" 2>/dev/null || echo 0)"
  project="$(cat "$RUN_DIR/project" 2>/dev/null)"
  echo "running pid $pid for $(($(date +%s) - started))s project=$project"
  echo "  log: $RUN_DIR/godot.log"
  a="$(shm_info)"
  sleep 2
  b="$(shm_info)"
  if [ -n "$a" ] && [ -n "$b" ]; then
    echo "$a $b" | awk '{printf "  frame: %sx%s counter=%s fps=%.1f\n", $5, $6, $7, ($7-$3)/2}'
  else
    echo "  frame: no shm frame at $(shm_path)"
  fi
  local url
  if url="$(web_url "$pid")"; then
    echo "  page: $url"
  else
    echo "  page: endpoint not answering"
  fi
  echo "  memory: $(mem_summary "$pid")"
  local last
  last="$(grep -a "XRSIM_TEST" "$RUN_DIR/godot.log" | tail -n1)"
  [ -n "$last" ] && echo "  last: $last"
  return 0
}

cmd_logs() {
  local n=80 follow=0 errors=0
  while [ $# -gt 0 ]; do
    case "$1" in
      -n) n="${2:?}"; shift 2 ;;
      -f) follow=1; shift ;;
      --errors) errors=1; shift ;;
      --run-dir) shift 2 ;;
      *) usage ;;
    esac
  done
  local log="$RUN_DIR/godot.log"
  [ -f "$log" ] || die "no log at $log"
  if [ "$errors" = 1 ]; then
    error_lines "$log" "$n"
  elif [ "$follow" = 1 ]; then
    tail -n "$n" -f "$log"
  else
    tail -n "$n" "$log"
  fi
}

main() {
  local cmd="${1:-}"
  [ -n "$cmd" ] || usage
  shift
  local args=("$@") i
  for ((i = 0; i < ${#args[@]}; i++)); do
    if [ "${args[$i]}" = "--run-dir" ] && [ $((i + 1)) -lt ${#args[@]} ]; then
      RUN_DIR="${args[$((i + 1))]}"
    fi
  done
  mkdir -p "$RUN_DIR"
  RUN_DIR="$(cd "$RUN_DIR" && pwd)"
  case "$cmd" in
    start) cmd_start "$@" ;;
    stop) cmd_stop ;;
    restart)
      cmd_stop
      if [ $# -eq 0 ] || { [ $# -eq 2 ] && [ "$1" = "--run-dir" ]; }; then
        [ -f "$RUN_DIR/start_args" ] || die "nothing to restart; use start <project_dir>"
        mapfile -t args <"$RUN_DIR/start_args"
        cmd_start "${args[@]}"
      else
        cmd_start "$@"
      fi
      ;;
    status) cmd_status ;;
    ensure)
      if alive "$(readpid godot.pid)"; then
        echo "run_on_xrsim: already running (pid $(readpid godot.pid))"
      else
        [ -f "$RUN_DIR/start_args" ] || die "nothing to restart; use start <project_dir>"
        mapfile -t args <"$RUN_DIR/start_args"
        cmd_stop >/dev/null
        cmd_start "${args[@]}"
      fi
      ;;
    logs) cmd_logs "$@" ;;
    -h | --help | help) usage ;;
    *) usage ;;
  esac
}

main "$@"
