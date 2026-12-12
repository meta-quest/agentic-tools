# Unity Pipeline HTTP API — Editor Control (REQUIRED)

Full setup and usage for driving the LIVE Unity editor over the `com.unity.pipeline` local HTTP API. This is the editor-control path referenced by the Step-1 [environment-checks.md](environment-checks.md) gate and by SKILL Step 4 (play-mode capture). See [Unity CLI — Installation, Syntax, and Command Selection](unity-cli.md) for the CLI it depends on.

## Table of Contents
- [Why this path](#why-this-path)
- [Required package](#required-package)
- [Install if missing](#install-if-missing)
- [Use it — the pipeline_exec.py helper](#use-it--the-pipeline_execpy-helper)
- [Context discipline](#context-discipline)
- [Functional check](#functional-check)
- [Key commands](#key-commands)
- [Gap — no input injection](#gap--no-input-injection)

## Why this path

**This is the reliable way to drive the LIVE editor** — enter play mode (→ XRSIM launches), query state, and capture the sim — and it is the path to use for unattended orchestration (your agent's non-interactive mode, for example `claude -p`). The Pipeline API is a plain authenticated HTTP call reachable from **Bash or PowerShell**, and it also underlies the `unity command` CLI.

## Required package

`com.unity.pipeline` **≥ `0.3.1-exp.1`** (or newer) in `Packages/manifest.json`, plus the `unity` CLI. The package auto-starts a loopback HTTP server whenever the editor is open. The floor exists for one **capability** reason, not a build quirk: **the version must support the `capture_game_view` / `capture_scene_view` commands** the verification flow depends on (early `0.2.x` builds lacked them). So don't trust a version *number* — confirm the *capability* at runtime: `unity pipeline list` (Pipeline=true) and `GET /api/commands` must include `capture_game_view`. Transport is version-agnostic: `pipeline_exec.py` handles whichever loopback family the build binds (IPv4 or IPv6). *(Verified against `0.3.1-exp.1`; newer builds are expected to be compatible.)*

## Install if missing

Safe with the editor open — it reimports. The portable path is a **manifest version pin** — Unity Package Manager resolves `com.unity.pipeline@0.3.1-exp.1` from the registry:
```bash
# Manifest pin (portable — UPM resolves from the registry, NO auth needed):
#   add  "com.unity.pipeline": "0.3.1-exp.1"  to Packages/manifest.json "dependencies"
# — or in the editor: Package Manager → + → "Add package by name" → com.unity.pipeline @ 0.3.1-exp.1
# then confirm: unity pipeline list   (Pipeline=true)
#
# Do NOT use `unity pipeline install` for unattended/orchestrated runs: it resolves from the package
# git repo and blocks on an interactive Unity/GitHub login (hangs the run). Manifest pin is the path.
```
Adding the package triggers a domain reload; wait for the editor to settle before the functional check.

## Use it — the `pipeline_exec.py` helper

**ALWAYS use the helper; do NOT hand-compose `curl`/`Invoke-RestMethod`.** Shell-quoting a bearer token + JSON body per call is error-prone and has broken real runs (bash eating `$var`, collapsed multi-line PowerShell). The skill ships a tiny stdlib-only helper that does the descriptor-read + authenticated POST for you. Run it from the project dir:
```bash
python3 "$HOME/.agents/skills/hz-unity-vr-game-build/references/pipeline_exec.py" editor_status
python3 "$HOME/.agents/skills/hz-unity-vr-game-build/references/pipeline_exec.py" wait_playing        # editor_play + poll until playMode=playing (recovers from the domain reload; re-reads the descriptor if the port moves)
python3 "$HOME/.agents/skills/hz-unity-vr-game-build/references/pipeline_exec.py" capture Screenshots/<id>.png   # writes the PNG to the given path (the helper normalizes however the build returns the image — inline base64 or a saved file)
python3 "$HOME/.agents/skills/hz-unity-vr-game-build/references/pipeline_exec.py" editor_stop
python3 "$HOME/.agents/skills/hz-unity-vr-game-build/references/pipeline_exec.py" <command> '{"json":"params"}'   # any available command (see GET /api/commands), optional JSON 2nd arg
```
It reads `port`+`evalToken` from `Library/Pipeline/.unity-pipeline-port` and POSTs to `http://<loopback>:<port>/api/exec`, trying the loopback families in turn (do NOT use `localhost` — it can resolve to a family the server isn't bound to). It prints the server's JSON (`{"success":true,"result":{...}}`); exit 0 on success. Add `--project <path>` if not running from the project dir.

## Context discipline

**Mandatory.** `ok:true` and a nonempty file mean the helper saved a capture; byte count is not a visual test. Inspect a downscaled image or crop for the expected object, placement, or material. Save the full PNG as evidence without loading full-size or base64 data into context. Leave the visual check unverified if no preview can be inspected. *(Raw API, only if the helper is unavailable: `POST /api/exec`, header `Authorization: Bearer <evalToken>`, body `{"command":"<name>","parameters":{}}`.)*

## Functional check

This is the editor-control gate for unattended runs: `editor_status` must return `{"status":"ready","compiling":false}`. If the descriptor file is missing, or the server returns `401`/refuses, the `com.unity.pipeline` package isn't installed or the editor isn't open — resolve that before any XRSIM verification. `GET /api/commands` lists the available commands.

## Key commands

`editor_status` (returns `status`, `compiling`, `domainReloadInProgress`, `playMode`), `editor_play`, `editor_stop`, `editor_pause`, `capture_game_view`, `capture_scene_view`, `screenshot` (save under `Assets/Screenshots/`), `recompile_status`, `test_status`, `build_status`.

## Gap — no input injection

The Pipeline API has NO runtime input injection (only `get/set_input_settings` project config). Play-mode + capture (does the scene render in the sim?) is fully covered; scripting a controller/hand **grab** still needs Meta XR Operator tools exposed through Meta VR CLI (OpenXR, play mode) or an on-device test.
