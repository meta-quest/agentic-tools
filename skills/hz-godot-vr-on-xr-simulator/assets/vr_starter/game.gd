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
# VR starter: a blank game to build on. A floor grid under a sky, both Meta Quest controllers with
# lasers, a world-space HUD, and empty hooks below. XRSim renders in software on a small VM: keep
# materials unshaded, meshes low-poly, and no lights, shadows or post effects.
# Lines starting with "XRSIM_TEST " are machine-readable events for agents and tests.
extends Node3D

# --- Your game -------------------------------------------------------------------------


func _on_game_start() -> void:
	pass


func _on_trigger_pressed(_hand: String) -> void:
	pass


func _on_trigger_released(_hand: String) -> void:
	pass


func _on_button_pressed(_hand: String, _button: String) -> void:
	# button: ax_button (A/X), by_button (B/Y), menu_button, grip_click, primary_click
	pass


func _on_thumbstick(_hand: String, _value: Vector2) -> void:
	pass


func _on_tick(_delta: float) -> void:
	pass


# --- Helpers ---------------------------------------------------------------------------


# Spawned bodies go under $World; restart_game() clears it.
func spawn_sphere(pos: Vector3, radius: float, color: Color, parent: Node = null) -> StaticBody3D:
	var mesh := SphereMesh.new()
	mesh.radius = radius
	mesh.height = radius * 2.0
	mesh.radial_segments = 16
	mesh.rings = 8
	var shape := SphereShape3D.new()
	shape.radius = radius
	return _spawn_body(mesh, shape, pos, color, parent)


func spawn_box(pos: Vector3, size: Vector3, color: Color, parent: Node = null) -> StaticBody3D:
	var mesh := BoxMesh.new()
	mesh.size = size
	var shape := BoxShape3D.new()
	shape.size = size
	return _spawn_body(mesh, shape, pos, color, parent)


func unshaded(color: Color) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = color
	return mat


func set_hud(text: String) -> void:
	$Hud.text = text


func restart_game() -> void:
	for node in $World.get_children():
		node.queue_free()
	set_hud("")
	log_event("restart", {})
	_on_game_start()


# Physics ray along the controller's aim; {} if nothing is hit within 20 m.
func aim_hit(hand: String) -> Dictionary:
	var c := _controller(hand)
	if not c.get_has_tracking_data():
		return {}
	var from := c.global_position
	var to := from - c.global_transform.basis.z * 20.0
	return get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from, to))


func pulse(hand: String) -> void:
	_controller(hand).trigger_haptic_pulse("haptic", 0.0, 0.5, 0.1, 0.0)


func log_event(kind: String, data: Dictionary) -> void:
	print("XRSIM_TEST ", kind, " ", JSON.stringify(data))


# --- Plumbing --------------------------------------------------------------------------

const ControllerModel := preload("res://controller_model.gd")
const FLOOR_COLOR := Color(0.22, 0.24, 0.28)
const GRID_COLOR := Color(0.45, 0.48, 0.54)

var _xr: XRInterface
var _since_status := 0.0
var _models := {}  # hand -> [controller model, grip XRController3D]


func _ready() -> void:
	_xr = XRServer.find_interface("OpenXR")
	if _xr == null or not _xr.is_initialized():
		log_event("openxr_failed", {"reason": "OpenXR interface not initialized"})
		get_tree().quit(1)
		return
	get_viewport().use_xr = true
	# Quit when the session ends so `run_on_xrsim.sh stop` can shut the app down cleanly.
	_xr.connect("session_stopping", get_tree().quit)
	_xr.connect("instance_exiting", get_tree().quit)
	for hand in ["left", "right"]:
		var c := _controller(hand)
		c.button_pressed.connect(_on_input.bind(hand, true))
		c.button_released.connect(_on_input.bind(hand, false))
		c.input_vector2_changed.connect(_on_vector2.bind(hand))
	_add_floor_grid()
	_add_controller_models()
	_on_game_start()
	log_event("ready", {"game": ProjectSettings.get_setting("application/config/name")})


func _process(delta: float) -> void:
	for hand in ["left", "right"]:
		_update_laser(hand)
	for hand in _models:
		_models[hand][0].update_from(_models[hand][1])
	_on_tick(delta)
	_since_status += delta
	if _since_status >= 1.0:
		_since_status = 0.0
		var hmd := XRServer.get_hmd_transform()
		log_event("status", {"fps": Engine.get_frames_per_second(), "head": _vec(hmd.origin),
			"right_aim": _vec(_controller("right").global_position) if _controller("right").get_has_tracking_data() else null})


var _pressed := {}


func _on_input(input_name: String, hand: String, pressed: bool) -> void:
	var key := hand + "/" + input_name
	# Godot reports every input as released once when a profile binds; skip those.
	if pressed == _pressed.get(key, false):
		return
	_pressed[key] = pressed
	log_event("input", {"hand": hand, "name": input_name, "pressed": pressed})
	if input_name == "trigger_click":
		if pressed:
			_on_trigger_pressed(hand)
		else:
			_on_trigger_released(hand)
	elif pressed:
		_on_button_pressed(hand, input_name)


func _on_vector2(input_name: String, value: Vector2, hand: String) -> void:
	if input_name == "primary":
		_on_thumbstick(hand, value)


func _update_laser(hand: String) -> void:
	var c := _controller(hand)
	var hit := aim_hit(hand)
	var length := 5.0
	if hit:
		length = c.global_position.distance_to(hit.position)
	var laser: Node3D = c.get_node("Laser")
	laser.scale = Vector3(1, 1, length)
	laser.position = Vector3(0, 0, -length / 2.0)
	var dot: Node3D = c.get_node("Hit")
	dot.visible = not hit.is_empty()
	dot.position = Vector3(0, 0, -length)


func _controller(hand: String) -> XRController3D:
	return $XROrigin3D/LeftHand if hand == "left" else $XROrigin3D/RightHand


# 1 m squares, so turning and moving show. Lines are antialiased and fade out in the distance.
const GRID_SHADER := """
shader_type spatial;
render_mode unshaded;
uniform vec3 floor_color;
uniform vec3 grid_color;
varying vec2 ground;
void vertex() {
	ground = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xz;
}
void fragment() {
	vec2 width = fwidth(ground);
	vec2 dist = abs(fract(ground - 0.5) - 0.5) / max(width * 1.5, vec2(0.0001));
	float line = 1.0 - min(min(dist.x, dist.y), 1.0);
	line *= clamp(1.0 - max(width.x, width.y) * 4.0, 0.0, 1.0);
	ALBEDO = mix(floor_color, grid_color, line);
}
"""


func _add_floor_grid() -> void:
	var shader := Shader.new()
	shader.code = GRID_SHADER
	var mat := ShaderMaterial.new()
	mat.shader = shader
	mat.set_shader_parameter("floor_color", FLOOR_COLOR)
	mat.set_shader_parameter("grid_color", GRID_COLOR)
	$Floor.material_override = mat


# Quest controllers on a grip-pose node per hand, with the model XRSim uses for the device profile
# (res://controllers/, copied from XRSim's assets). The box stays when the model is missing.
func _add_controller_models() -> void:
	var system: String = _xr.get_system_info().get("OpenXRSystemName", "")
	for hand in ["left", "right"]:
		var file := "ruby_%s_controller.glb" % hand  # Touch Plus: Quest 3, 3S
		if system.contains("Quest2"):
			file = "quest2_controller_%s.glb" % hand
		elif system.contains("Quest Pro"):
			file = "starlet_%s_controller.glb" % hand
		var grip := XRController3D.new()
		grip.name = hand.capitalize() + "Grip"
		grip.tracker = _controller(hand).tracker
		grip.pose = &"grip"
		grip.show_when_tracked = true
		$XROrigin3D.add_child(grip)
		var model := ControllerModel.new()
		grip.add_child(model)
		var loaded := model.load_model("res://controllers/" + file)
		if loaded:
			_controller(hand).get_node("Body").visible = false
			_models[hand] = [model, grip]
		log_event("controller_model", {"hand": hand, "system": system, "file": file, "loaded": loaded})


func _spawn_body(mesh: Mesh, shape: Shape3D, pos: Vector3, color: Color, parent: Node) -> StaticBody3D:
	var body := StaticBody3D.new()
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = unshaded(color)
	var col := CollisionShape3D.new()
	col.shape = shape
	body.add_child(mi)
	body.add_child(col)
	(parent if parent else $World).add_child(body)
	body.global_position = pos
	return body


func _vec(v: Vector3) -> Array:
	return [snappedf(v.x, 0.01), snappedf(v.y, 0.01), snappedf(v.z, 0.01)]
