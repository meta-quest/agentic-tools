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
# Shared XRSim test scene. Prints one machine-readable line per event:
#   XRSIM_TEST <kind> <json>
# kinds: ready, session, profile, controller, hmd (once per second), openxr_failed.
# Yaw convention matches Web XRSim /input: yaw_deg > 0 = turned left, pitch_deg > 0 = looking up.
extends Node3D

var _xr: XRInterface
var _since_hmd := 0.0
var _pressed := {}
var _values := {}


func _ready() -> void:
	_xr = XRServer.find_interface("OpenXR")
	if _xr == null or not _xr.is_initialized():
		_emit("openxr_failed", {"reason": "OpenXR interface not initialized"})
		get_tree().quit(1)
		return
	get_viewport().use_xr = true
	for sig in ["session_begun", "session_visible", "session_focussed", "session_stopping"]:
		_xr.connect(sig, _on_session.bind(sig.trim_prefix("session_")))
	_xr.connect("instance_exiting", _on_session.bind("exiting"))
	for c: XRController3D in [$XROrigin3D/LeftController, $XROrigin3D/RightController]:
		var hand := "left" if c.tracker == &"left_hand" else "right"
		c.button_pressed.connect(_on_button.bind(hand, true))
		c.button_released.connect(_on_button.bind(hand, false))
		c.input_float_changed.connect(_on_float.bind(hand))
		c.profile_changed.connect(func(p): _emit("profile", {"hand": hand, "profile": p}))
	var info := _xr.get_system_info()
	_emit(
		"ready",
		{
			"scene": "xrsim_test_scene",
			"runtime": "%s %s" % [info.get("XRRuntimeName", ""), info.get("XRRuntimeVersion", "")],
			"godot": Engine.get_version_info()["string"],
			"app_left_eye_fov_deg": _fov(0),
			"red_cube": _vec($RedCube.global_position),
		}
	)


func _process(delta: float) -> void:
	_since_hmd += delta
	if _since_hmd < 1.0:
		return
	_since_hmd = 0.0
	var hmd := XRServer.get_hmd_transform()
	var fwd := -hmd.basis.z
	var to_cube: Vector3 = ($RedCube.global_position - hmd.origin).normalized()
	_emit(
		"hmd",
		{
			"position": _vec(hmd.origin),
			"yaw_deg": snappedf(rad_to_deg(atan2(-fwd.x, -fwd.z)), 0.1),
			"pitch_deg": snappedf(rad_to_deg(asin(clampf(fwd.y, -1.0, 1.0))), 0.1),
			"red_cube_off_center_deg": snappedf(rad_to_deg(fwd.angle_to(to_cube)), 0.1),
			"fps": Engine.get_frames_per_second(),
			"frames": Engine.get_frames_drawn(),
		}
	)


func _on_button(input_name: String, hand: String, pressed: bool) -> void:
	var key := hand + "/" + input_name
	# Godot reports every input as released once when a profile binds; skip those.
	if not pressed and not _pressed.has(key):
		return
	if pressed:
		_pressed[key] = true
	else:
		_pressed.erase(key)
	_emit("controller", {"hand": hand, "event": "pressed" if pressed else "released", "name": input_name})


func _on_float(input_name: String, value: float, hand: String) -> void:
	var key := hand + "/" + input_name
	var v := snappedf(value, 0.01)
	if is_equal_approx(_values.get(key, 0.0), v):
		return
	_values[key] = v
	_emit("controller", {"hand": hand, "event": "value", "name": input_name, "value": v})


func _on_session(state: String) -> void:
	_emit("session", {"state": state})
	# Lets `run_on_xrsim.sh stop` end the app through openxr_exit_session.
	if state == "stopping" or state == "exiting":
		get_tree().quit()


func _fov(view: int) -> Dictionary:
	var inv := _xr.get_projection_for_view(view, 1.0, 0.1, 100.0).inverse()
	var edge := func(x: float, y: float) -> float:
		var v: Vector4 = inv * Vector4(x, y, 0.5, 1.0)
		var d := Vector3(v.x, v.y, v.z) / v.w
		return rad_to_deg(atan2(d.x if y == 0.0 else d.y, -d.z))
	return {
		"left": snappedf(edge.call(-1.0, 0.0), 0.1),
		"right": snappedf(edge.call(1.0, 0.0), 0.1),
		"down": snappedf(edge.call(0.0, -1.0), 0.1),
		"up": snappedf(edge.call(0.0, 1.0), 0.1),
	}


func _vec(v: Vector3) -> Array:
	return [snappedf(v.x, 0.001), snappedf(v.y, 0.001), snappedf(v.z, 0.001)]


func _emit(kind: String, data: Dictionary) -> void:
	print("XRSIM_TEST ", kind, " ", JSON.stringify(data))
