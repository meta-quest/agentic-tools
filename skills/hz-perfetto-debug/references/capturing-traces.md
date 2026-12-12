# Capturing Perfetto Traces on Meta VR

## Overview

Perfetto traces record detailed timing information about CPU scheduling, GPU rendering, and application behavior. A good trace is the foundation of any performance investigation.

## Capture with metavr

### Basic Capture

Capture a trace from the currently running VR app on a connected Meta VR device:

```bash
metavr perf capture
```

Standard mode auto-detects the foreground VR app and captures five seconds of
CPU scheduling, GPU metrics, and XR runtime tracing. metavr pulls the
`.pftrace` file to your local machine.

### Specifying Duration and App

```bash
# 10-second capture targeting a specific app
metavr perf capture --duration 10000 --app com.example.myapp

# Short 2-second capture for frame timing
metavr perf capture --duration 2000
```

### Enabling Additional Trace Categories

Standard mode enables CPU scheduling, GPU metrics, and XR runtime tracing, but not GPU render stages. Presets override the individual category flags. On the CLI, custom mode always records CPU scheduling and GPU metrics; there are no flags to turn them off. Use `--mode custom` to choose which other categories to add.

```bash
# GPU render stages and XR runtime tracing together
metavr perf capture --mode vr

# Enable these two categories explicitly in custom mode
metavr perf capture --mode custom --gpu-render-stage --xr-runtime

# Use the full preset, including Vulkan and extended scheduling events
metavr perf capture --mode full
```

GPU render-stage tracing can inflate App-GPU frame times. Use `vr`, `full`, or
custom captures with `--gpu-render-stage` to diagnose individual render passes.
Use `--mode standard` for baseline App-GPU frame timing; it doesn't trace
render stages, but its GPU counters can still affect CPU render-thread timing.

### Custom Output Name

```bash
metavr perf capture -o my-session-name
```

The trace is saved locally and appears in `metavr perf traces` output.

### Capture Options Reference

| Option | Default / scope | Description |
|--------|-----------------|-------------|
| `--mode <mode>` | `standard` | `standard`, `gpu`, `cpu`, `memory`, `lightweight`, `full`, `vr` (alias `xr`), or `custom` |
| `--duration <ms>` | 5000 | Capture duration in milliseconds |
| `--app <package>` | Auto-detect | Target app package name |
| `-o, --output <name>` | Auto-generated | Output filename (without extension) |
| `--gpu-render-stage` | Custom only | Enable GPU render stage tracing |
| `--gpu-metrics` | Always on in CLI custom mode | Presets control whether GPU metrics tracing is enabled |
| `--cpu-scheduling` | Always on in CLI custom mode | Presets control whether CPU scheduling tracing is enabled |
| `--xr-runtime` | Custom only | Enable XR runtime metrics |

## Programmatic Capture

For automated testing pipelines and CI environments, use the Perfetto SDK to trigger traces from within the application or test harness. This does not require metavr or a USB connection.

## Trace Duration Guidelines

| Use Case | Recommended Duration | Notes |
|----------|---------------------|-------|
| Frame timing analysis | 2-5 seconds | Captures 140-450 frames at 90 Hz |
| Stutter investigation | 5-10 seconds | Longer window to catch intermittent hitches |
| Thermal throttling | 30-60 seconds | Thermal events happen over longer periods |
| Loading screen analysis | Cover full load | Start before load, stop after scene is active |
| Startup profiling | 10-20 seconds | From app launch to first rendered frame |

**Important**: Traces over 10 seconds generate large files (100+ MB) and take longer to process. Use the shortest duration that captures the issue.

## Trace Categories

Presets choose the data sources below. The listed category flags apply only in custom mode:

| Category | Captured By | What It Records |
|----------|------------|-----------------|
| CPU scheduling | `--cpu-scheduling` (default on) | Thread states, context switches, sched events |
| GPU metrics | `--gpu-metrics` (default on) | GPU hardware counters (ALU, texture fetch, vertex) |
| GPU render stages | `--gpu-render-stage` | Per-pass GPU timing, surface workloads |
| XR runtime | `--xr-runtime` (on in Standard) | OpenXR frame timing, compositor metrics |
| App trace events | Always on | App-instrumented trace markers (atrace) |
| Process stats | Always on | Process-level CPU/memory stats |

## Finding Traces

After capture, traces are stored locally and discoverable via:

```bash
metavr perf traces
```

This lists `.pftrace` files sorted newest first, searching standard directories including `~/Documents`, `~/Downloads`, and the current working directory.

## Verifying a Captured Trace

After capture, verify the trace is usable before starting analysis:

```bash
# List available traces (most recent first)
metavr perf traces

# Load the trace
metavr perf load <session-id>

# Quick validation query
metavr perf query <session-id> "SELECT (MAX(ts) - MIN(ts)) / 1e9 AS duration_sec, COUNT(*) AS slices FROM slice"
```

A good trace should have:
- Duration of at least 2 seconds
- Several thousand slices (typically 5,000-50,000 for a 5-second trace)
- The target application process present in the process list

## Troubleshooting Capture Issues

| Problem | Cause | Solution |
|---------|-------|----------|
| No device found | Device not connected or not authorized | Run `metavr device list` to check connection. Ensure USB debugging is enabled and authorized. |
| Empty or very small trace | Perfetto daemon not running on device | Check device logs. May need to restart the device. |
| Missing GPU data | GPU trace events not enabled | Use `--mode vr` for GPU render stages and counters, or add `--gpu-render-stage` to a custom capture (GPU metrics are already on) |
| Missing app slices | App not using atrace/Trace API | Ensure app has tracing instrumentation enabled |
| App not auto-detected | No VR app in foreground | Specify the app explicitly with `--app <package>` |
| Very large trace (>500 MB) | Too many categories or too long | Reduce `--duration`. Use `--mode cpu` for thread scheduling without GPU data, or `--mode lightweight` if app markers and process stats are enough. |
