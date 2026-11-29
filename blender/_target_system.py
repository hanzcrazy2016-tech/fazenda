import sys

# ---------- player.gd ----------
p = r"D:\Opencode\Games\Fazenda\scripts\player.gd"
t = open(p, encoding='utf-8').read()

old = '''@onready var visual: Node3D = $Visual
@onready var cam_pivot: Node3D = $CameraPivot
@onready var spring_arm: SpringArm3D = $CameraPivot/SpringArm3D'''
new = '''@onready var visual: Node3D = $Visual
@onready var cam_pivot: Node3D = $CameraPivot
@onready var spring_arm: SpringArm3D = $CameraPivot/SpringArm3D
@onready var camera: Camera3D = $CameraPivot/SpringArm3D/Camera3D'''
assert old in t, 'onready'
t = t.replace(old, new)

old = '''var current_prompt: String = ""
var _model: Node3D'''
new = '''var current_prompt: String = ""
var targeted_plot: Node = null
var target_info: Dictionary = {}
var _model: Node3D'''
assert old in t, 'vars'
t = t.replace(old, new)

old = '''func get_interaction_prompt() -> String:
	return current_prompt


func _unhandled_input'''
new = '''func get_interaction_prompt() -> String:
	return current_prompt

func get_target_info() -> Dictionary:
	return target_info


func _unhandled_input'''
assert old in t, 'getter'
t = t.replace(old, new)

old = '''func _update_interaction() -> void:
	current_prompt = ""
	var world := get_parent().get_node_or_null("World")
	if world == null or not world.has_method("get_nearest_interactable_plot"):
		return
	var plot = world.get_nearest_interactable_plot(global_position, 2.2)'''
new = '''func _update_interaction() -> void:
	current_prompt = ""
	var world := get_parent().get_node_or_null("World")
	if world == null or not world.has_method("get_nearest_interactable_plot"):
		return
	var plot = null
	if targeted_plot and is_instance_valid(targeted_plot) and targeted_plot.has_method("can_interact") and targeted_plot.can_interact() and global_position.distance_to(targeted_plot.global_position) <= 2.2:
		plot = targeted_plot
	else:
		plot = world.get_nearest_interactable_plot(global_position, 2.2)'''
assert old in t, 'interaction'
t = t.replace(old, new)

old = '''func _process(delta: float) -> void:
	if Engine.is_editor_hint():
		if _anim and _anim.has_animation("Idle"):
			if _anim.current_animation != "Idle":
				_anim.play("Idle")

func _play_anim'''
new = '''func _process(delta: float) -> void:
	if Engine.is_editor_hint():
		if _anim and _anim.has_animation("Idle"):
			if _anim.current_animation != "Idle":
				_anim.play("Idle")
		return
	_update_target()

func _update_target() -> void:
	target_info.clear()
	targeted_plot = null
	if camera == null or get_world_3d() == null:
		return
	var from := camera.global_position
	var to := from - camera.global_transform.basis.z * 12.0
	var query := PhysicsRayQueryParameters3D.create(from, to)
	query.collide_with_areas = true
	query.collide_with_bodies = true
	query.exclude = [get_rid()]
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty():
		return
	var collider: Object = hit.get("collider")
	var node := collider as Node
	if collider is Area3D:
		node = collider.get_parent()
	if node == null:
		return
	var owner := node
	while owner != null:
		if owner.has_method("get_display_name") or owner.has_meta("display_name"):
			break
		owner = owner.get_parent()
	if owner == null:
		return
	if owner.has_method("get_crop_name"):
		targeted_plot = owner
		target_info["name"] = owner.get_crop_name()
		var st := owner.get("state")
		if st == 0:
			target_info["status"] = "Canteiro vazio"
		elif st == 1:
			target_info["status"] = "Crescendo..."
		elif st == 2:
			target_info["status"] = "Pronto para colher"
		if owner.has_method("can_interact") and owner.can_interact() and global_position.distance_to(owner.global_position) <= 2.2:
			var verb := "Plantar" if st == 0 else "Colher"
			target_info["action"] = "[E] %s %s" % [verb, owner.get_crop_name().to_lower()]
	else:
		var dn := ""
		if owner.has_method("get_display_name"):
			dn = owner.get_display_name()
		elif owner.has_meta("display_name"):
			dn = str(owner.get_meta("display_name"))
		if dn != "":
			target_info["name"] = dn

func _play_anim'''
assert old in t, 'process'
t = t.replace(old, new)
open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('player ok')

# ---------- plot.gd ----------
p = r"D:\Opencode\Games\Fazenda\scripts\plot.gd"
t = open(p, encoding='utf-8').read()
old = '''	return "Cultivo"

func _build_crop(parent: Node3D) -> void:'''
new = '''	return "Cultivo"

func get_display_name() -> String:
	return get_crop_name()

func _build_crop(parent: Node3D) -> void:'''
assert old in t, 'plot display'
t = t.replace(old, new)
open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('plot ok')

# ---------- world.gd ----------
p = r"D:\Opencode\Games\Fazenda\scripts\world.gd"
t = open(p, encoding='utf-8').read()

pairs = [
('''	shape.size = Vector3(6.8, 3.4, 5.6)
	col.shape = shape
	col.position = Vector3(0, 1.7, 0)
	sb.add_child(col)
	add_child(sb)''', 'Casa'),
('''	shape.size = Vector3(5.6, 3.0, 4.6)
	col.shape = shape
	col.position = Vector3(0, 1.5, 0)
	sb.add_child(col)
	add_child(sb)''', 'Celeiro'),
('''	shape.radius = 1.7
	shape.height = 4.5
	col.shape = shape
	col.position = Vector3(0, 2.2, 0)
	sb.add_child(col)
	add_child(sb)''', 'Moinho'),
('''	shape.radius = 1.25
	shape.height = 1.1
	col.shape = shape
	col.position = Vector3(0, 0.55, 0)
	sb.add_child(col)
	add_child(sb)''', 'Poço'),
('''	col.shape = shape
	col.position = Vector3(0, size.y * 0.5, 0)
	sb.add_child(col)
	add_child(sb)''', 'Cerca'),
('''	shape.height = h + 0.5
	col.shape = shape
	col.position = Vector3(0, (h + 0.5) * 0.5, 0)
	sb.add_child(col)''', 'Árvore'),
]
for old, name in pairs:
    assert old in t, 'world pair ' + name
    new = old.replace('\tadd_child(sb)' if '\tadd_child(sb)' in old else '\tsb.add_child(col)', 
                      ('\tsb.set_meta("display_name", "' + name + '")\n\tadd_child(sb)' if '\tadd_child(sb)' in old else '\tsb.set_meta("display_name", "' + name + '")\n\tsb.add_child(col)'))
    t = t.replace(old, new, 1)
open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('world ok')
