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
# A Quest controller drawn with XR Simulator's own model (the glTF its XR_FB_render_model serves)
# and animated from input the way the Meta XR Core SDK does (OVRGLTFAnimatinonNode): each part
# blends from its rest pose toward one keyframe of the model's animation.
# Put it under an XRController3D with pose = &"grip": the models' origin is the grip pose.
extends Node3D

# Bone name suffix -> [action, keyframe index]
const PARTS := {
	"b_button_a": ["ax_button", 5],
	"b_button_x": ["ax_button", 5],
	"b_button_b": ["by_button", 8],
	"b_button_y": ["by_button", 8],
	"b_button_oculus": ["menu_button", 24],
	"b_trigger_front": ["trigger", 16],
	"b_trigger_grip": ["grip", 21],
}
const THUMBSTICK := "b_thumbstick"
# Full-deflection keyframes for the thumbstick, in the order of DIRECTIONS.
const THUMBSTICK_KEYFRAMES := [29, 39, 34, 40, 31, 36, 32, 37]
const DIRECTIONS := [
	Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(1, -1),
	Vector2(0, -1), Vector2(-1, -1), Vector2(-1, 0), Vector2(-1, 1),
]
const BUTTONS := ["ax_button", "by_button", "menu_button"]

var _skeleton: Skeleton3D
var _parts := {}  # bone index -> {action, rest_pos, rest_rot, pos, rot, rots}


# Returns false (and adds nothing) when the model cannot be loaded.
func load_model(path: String) -> bool:
	if not FileAccess.file_exists(path):
		return false
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	state.create_animations = false
	if doc.append_from_file(path, state) != OK:
		return false
	var scene := doc.generate_scene(state)
	if scene == null:
		return false
	add_child(scene)
	# The materials stay lit: unshaded, the black face plate, buttons and thumbstick merge into one shape.
	for mi: MeshInstance3D in scene.find_children("*", "MeshInstance3D", true, false):
		if mi.name.to_lower().contains("battery"):
			mi.visible = false
	var skeletons := scene.find_children("*", "Skeleton3D", true, false)
	if not skeletons.is_empty():
		_skeleton = skeletons[0]
		_read_parts(FileAccess.get_file_as_bytes(path))
	return true


func update_from(controller: XRController3D) -> void:
	if _skeleton == null:
		return
	for bone: int in _parts:
		var p: Dictionary = _parts[bone]
		if p.action == "primary":
			_skeleton.set_bone_pose_rotation(bone, _thumbstick_rotation(p, controller.get_vector2("primary")))
			continue
		var t: float
		if p.action in BUTTONS:
			t = 1.0 if controller.is_button_pressed(p.action) else 0.0
		else:
			t = clampf(controller.get_float(p.action), 0.0, 1.0)
		if p.rot is Quaternion:
			_skeleton.set_bone_pose_rotation(bone, p.rest_rot.slerp(p.rot, t))
		if p.pos is Vector3:
			_skeleton.set_bone_pose_position(bone, p.rest_pos.lerp(p.pos, t))


# Blends the two neighboring directions with barycentric weights, as the SDK does.
func _thumbstick_rotation(p: Dictionary, v: Vector2) -> Quaternion:
	var q: Quaternion = p.rest_rot
	if v.length() < 0.005 or p.rots.size() != DIRECTIONS.size():
		return q
	var i := int(fposmod(atan2(v.x, v.y), TAU) / (TAU / 8.0)) % 8
	var j := (i + 1) % 8
	var e1: Vector2 = DIRECTIONS[i]
	var e2: Vector2 = DIRECTIONS[j]
	var d11 := e1.dot(e1)
	var d12 := e1.dot(e2)
	var d22 := e2.dot(e2)
	var inv := 1.0 / (d11 * d22 - d12 * d12)
	var w1 := clampf((d22 * e1.dot(v) - d12 * e2.dot(v)) * inv, 0.0, 1.0)
	var w2 := clampf((d11 * e2.dot(v) - d12 * e1.dot(v)) * inv, 0.0, 1.0)
	q = q.slerp(p.rots[i], w1)
	return q.slerp(p.rots[j], w2)


# Reads the keyframes straight from the .glb: the imported Animation does not keep keyframe indices.
func _read_parts(glb: PackedByteArray) -> void:
	if glb.size() < 20:
		return
	var json_len := glb.decode_u32(12)
	var parsed: Variant = JSON.parse_string(glb.slice(20, 20 + json_len).get_string_from_utf8())
	if not parsed is Dictionary:
		return
	var gltf: Dictionary = parsed
	var bin_start := 20 + json_len + 8
	var anims: Array = gltf.get("animations", [])
	var nodes: Array = gltf.get("nodes", [])
	if anims.is_empty():
		return
	var anim: Dictionary = anims[0]
	var samplers: Array = anim.get("samplers", [])
	for channel: Dictionary in anim.get("channels", []):
		var target: Dictionary = channel.get("target", {})
		var kind: String = target.get("path", "")
		var node_index := int(target.get("node", -1))
		var sampler_index := int(channel.get("sampler", -1))
		if kind != "rotation" and kind != "translation":
			continue
		if node_index < 0 or node_index >= nodes.size() or sampler_index < 0 or sampler_index >= samplers.size():
			continue
		var node_name: String = nodes[node_index].get("name", "")
		var action := ""
		var keyframe := -1
		if node_name.ends_with(THUMBSTICK):
			action = "primary"
		else:
			for suffix: String in PARTS:
				if node_name.ends_with(suffix):
					action = PARTS[suffix][0]
					keyframe = PARTS[suffix][1]
		var bone := _skeleton.find_bone(node_name)
		if action == "" or bone < 0:
			continue
		if not _parts.has(bone):
			var rest := _skeleton.get_bone_rest(bone)
			_parts[bone] = {"action": action, "rest_pos": rest.origin,
				"rest_rot": rest.basis.get_rotation_quaternion(), "pos": null, "rot": null, "rots": []}
		var keys := _read_accessor(gltf, glb, bin_start, int(samplers[sampler_index].get("output", -1)))
		var p: Dictionary = _parts[bone]
		if action == "primary":
			if kind == "rotation":
				p.rots = THUMBSTICK_KEYFRAMES.filter(func(k): return k < keys.size()).map(func(k): return keys[k])
		elif keyframe < keys.size():
			p["rot" if kind == "rotation" else "pos"] = keys[keyframe]


# Float VEC3/VEC4 keyframes only; anything else (quantized, out of range) returns [].
func _read_accessor(gltf: Dictionary, glb: PackedByteArray, bin_start: int, index: int) -> Array:
	var accessors: Array = gltf.get("accessors", [])
	var views: Array = gltf.get("bufferViews", [])
	if index < 0 or index >= accessors.size():
		return []
	var acc: Dictionary = accessors[index]
	var view_index := int(acc.get("bufferView", -1))
	var kind: String = acc.get("type", "")
	if int(acc.get("componentType", 0)) != 5126 or (kind != "VEC3" and kind != "VEC4") or view_index < 0 or view_index >= views.size():
		return []
	var view: Dictionary = views[view_index]
	var comps := 4 if kind == "VEC4" else 3
	var stride := int(view.get("byteStride", comps * 4))
	var base := bin_start + int(view.get("byteOffset", 0)) + int(acc.get("byteOffset", 0))
	var count := int(acc.get("count", 0))
	if count <= 0 or base + (count - 1) * stride + comps * 4 > glb.size():
		return []
	var out := []
	for k in count:
		var o := base + k * stride
		if comps == 4:
			out.append(Quaternion(glb.decode_float(o), glb.decode_float(o + 4), glb.decode_float(o + 8), glb.decode_float(o + 12)))
		else:
			out.append(Vector3(glb.decode_float(o), glb.decode_float(o + 4), glb.decode_float(o + 8)))
	return out
