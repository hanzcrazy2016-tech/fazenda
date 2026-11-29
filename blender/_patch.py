import sys
path = r"D:\Opencode\Games\Fazenda\scripts\player.gd"
text = open(path, encoding="utf-8").read()
old = """func _build_character() -> void:
	for c in visual.get_children():
		c.free()
	_model = null
	_anim = null

	if MODEL_SCENE == null:
		return
	var inst := MODEL_SCENE.instantiate()
	inst.name = "PersonModel"
	# Adjust transform: model was exported from Blender; center/scale may need tuning.
	# Place feet near visual origin. Collision is centered at ~0.64 above player origin.
	inst.position = Vector3(0, 0, 0)
	inst.rotation = Vector3(0, 0, 0)
	inst.scale = Vector3.ONE
	visual.add_child(inst)
	_model = inst

	_anim = _find_animation_player(inst)
	if _anim:
		# ensure looping
		for aname in _anim.get_animation_list():
			var a := _anim.get_animation(aname)
			if a:
				a.loop_mode = Animation.LOOP_LINEAR
		if _anim.has_animation("Idle"):
			_anim.play("Idle")
		elif _anim.get_animation_list().size() > 0:
			_anim.play(_anim.get_animation_list()[0])"""
new = """func _build_character() -> void:
	for c in visual.get_children():
		c.free()
	_model = null
	_anim = null

	if MODEL_SCENE == null:
		return
	var inst := MODEL_SCENE.instantiate()
	inst.name = "PersonModel"
	visual.add_child(inst)
	_model = inst
	_fit_model(inst)

	_anim = _find_animation_player(inst)
	if _anim:
		for aname in _anim.get_animation_list():
			var a := _anim.get_animation(aname)
			if a:
				a.loop_mode = Animation.LOOP_LINEAR
		_play_anim("Idle")

func _fit_model(inst: Node3D) -> void:
	# Auto-fit imported model: feet at y=0 in Visual, target height ~1.7m.
	var aabb := _combined_aabb(inst)
	var size := aabb.size
	if size.y <= 0.001:
		return
	var target_h := 1.7
	var s := target_h / size.y
	inst.scale = Vector3.ONE * s
	aabb = _combined_aabb(inst)
	var center := aabb.position + aabb.size * 0.5
	inst.position = Vector3(-center.x, -aabb.position.y, -center.z)
	inst.rotation.y = PI

func _combined_aabb(node: Node) -> AABB:
	var found := false
	var result := AABB()
	if node is VisualInstance3D:
		var vi := node as VisualInstance3D
		result = vi.global_transform * vi.get_aabb()
		found = true
	for child in node.get_children():
		var child_aabb := _combined_aabb(child)
		if child_aabb.size.length() <= 0.0001:
			continue
		if not found:
			result = child_aabb
			found = true
		else:
			result = result.merge(child_aabb)
	if not found:
		return AABB(Vector3.ZERO, Vector3.ZERO)
	return result"""
if old not in text:
    print("not found")
    sys.exit(1)
open(path, "w", encoding="utf-8", newline="\n").write(text.replace(old, new))
print("ok")
