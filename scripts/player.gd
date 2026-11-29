@tool
extends CharacterBody3D

@export var speed: float = 5.2
@export var run_speed: float = 8.5
@export var jump_velocity: float = 5.5
@export var rotation_speed: float = 10.0
@export var mouse_sensitivity: float = 0.003
@export var acceleration: float = 14.0
@export var deceleration: float = 16.0
@export var air_control: float = 0.55
@export var coyote_time: float = 0.12
@export var jump_buffer_time: float = 0.12
@export var fall_gravity_multiplier: float = 1.8
@export var max_stamina: float = 100.0
@export var stamina_run_drain: float = 18.0
@export var stamina_jump_cost: float = 20.0
@export var stamina_recover: float = 22.0

const MODEL_SCENE := preload("res://assets/models/person.glb")

var gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity")
const CAM_YAW_DEFAULT := 0.0
const CAM_PITCH_DEFAULT := -0.32
const CAM_DISTANCE_DEFAULT := 3.8
const CAM_ZOOM_MIN := 1.8
const CAM_ZOOM_MAX := 7.0
const CAM_ZOOM_STEP := 0.4

var cam_yaw: float = CAM_YAW_DEFAULT
var cam_pitch: float = CAM_PITCH_DEFAULT
var walk_t: float = 0.0
var idle_t: float = 0.0
var stamina: float = 100.0
var coyote_timer: float = 0.0
var jump_buffer_timer: float = 0.0
var was_on_floor: bool = false
var current_prompt: String = ""
var targeted_plot: Node = null
var target_info: Dictionary = {}
var _model: Node3D
var _anim: AnimationPlayer

@onready var visual: Node3D = $Visual
@onready var cam_pivot: Node3D = $CameraPivot
@onready var spring_arm: SpringArm3D = $CameraPivot/SpringArm3D
@onready var camera: Camera3D = $CameraPivot/SpringArm3D/Camera3D

func _ready() -> void:
	stamina = max_stamina
	if not Engine.is_editor_hint():
		Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
	_build_character()
	cam_yaw = CAM_YAW_DEFAULT
	cam_pitch = CAM_PITCH_DEFAULT
	if cam_pivot:
		cam_pivot.position = Vector3(0, 1.5, 0)
		cam_pivot.rotation = Vector3(cam_pitch, cam_yaw, 0)
	if spring_arm:
		spring_arm.spring_length = CAM_DISTANCE_DEFAULT
		spring_arm.collision_mask = 0
		spring_arm.position = Vector3.ZERO
		spring_arm.rotation = Vector3.ZERO

func get_stamina() -> float:
	return stamina

func get_max_stamina() -> float:
	return max_stamina

func get_interaction_prompt() -> String:
	return current_prompt

func get_target_info() -> Dictionary:
	return target_info


func _unhandled_input(event: InputEvent) -> void:
	if Engine.is_editor_hint():
		return
	if event is InputEventMouseMotion and Input.get_mouse_mode() == Input.MOUSE_MODE_CAPTURED:
		cam_yaw -= event.relative.x * mouse_sensitivity
		cam_pitch -= event.relative.y * mouse_sensitivity
		cam_pitch = clamp(cam_pitch, -1.55, 0.4)
		cam_pivot.rotation.y = cam_yaw
		cam_pivot.rotation.x = cam_pitch
	if event is InputEventMouseButton and event.pressed and spring_arm:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP:
			spring_arm.spring_length = clamp(spring_arm.spring_length - CAM_ZOOM_STEP, CAM_ZOOM_MIN, CAM_ZOOM_MAX)
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			spring_arm.spring_length = clamp(spring_arm.spring_length + CAM_ZOOM_STEP, CAM_ZOOM_MIN, CAM_ZOOM_MAX)
	if event.is_action_pressed("ui_cancel"):
		if Input.get_mouse_mode() == Input.MOUSE_MODE_CAPTURED:
			Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		else:
			Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)

func _physics_process(delta: float) -> void:
	if Engine.is_editor_hint():
		return

	var on_floor := is_on_floor()
	if on_floor:
		coyote_timer = coyote_time
	elif was_on_floor:
		coyote_timer = coyote_time
	else:
		coyote_timer = max(coyote_timer - delta, 0.0)

	if Input.is_action_just_pressed("jump"):
		jump_buffer_timer = jump_buffer_time
	else:
		jump_buffer_timer = max(jump_buffer_timer - delta, 0.0)

	if not on_floor:
		var g := gravity * fall_gravity_multiplier if velocity.y < 0.0 else gravity
		velocity.y -= g * delta

	var input_dir := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var direction := (transform.basis * Vector3(input_dir.x, 0, input_dir.y))
	direction = direction.rotated(Vector3.UP, cam_pivot.global_rotation.y)
	direction.y = 0.0
	var moving := direction.length() > 0.001
	if moving:
		direction = direction.normalized()

	var wants_run := Input.is_action_pressed("run") and moving and on_floor and stamina > 0.1
	var current_speed := run_speed if wants_run else speed
	var target_vel := direction * current_speed if moving else Vector3.ZERO
	var accel_rate := acceleration if moving else deceleration
	if not on_floor:
		accel_rate *= air_control
	elif not moving:
		# parada imediata no chão para evitar deslizada
		velocity.x = 0.0
		velocity.z = 0.0
		accel_rate = 0.0
	if accel_rate > 0.0:
		velocity.x = move_toward(velocity.x, target_vel.x, accel_rate * delta)
		velocity.z = move_toward(velocity.z, target_vel.z, accel_rate * delta)

	if moving:
		var target_rot := atan2(direction.x, direction.z)
		visual.rotation.y = lerp_angle(visual.rotation.y, target_rot, rotation_speed * delta)

	var can_jump := jump_buffer_timer > 0.0 and (on_floor or coyote_timer > 0.0) and stamina >= stamina_jump_cost
	if can_jump:
		velocity.y = jump_velocity
		jump_buffer_timer = 0.0
		coyote_timer = 0.0
		stamina = max(stamina - stamina_jump_cost, 0.0)
		on_floor = false

	if wants_run:
		stamina = max(stamina - stamina_run_drain * delta, 0.0)
	else:
		stamina = min(stamina + stamina_recover * delta, max_stamina)

	if not on_floor:
		if velocity.y > 0.0:
			_play_anim("Jump")
		else:
			_play_anim("Fall")
		if _anim:
			_anim.speed_scale = 1.0
	elif moving:
		if wants_run:
			_play_anim("Run")
		else:
			_play_anim("Walk")
		if _anim:
			_anim.speed_scale = 1.0
	else:
		_play_anim("Idle")
		if _anim:
			_anim.speed_scale = 1.0

	_update_interaction()
	was_on_floor = on_floor
	move_and_slide()

func _update_interaction() -> void:
	current_prompt = ""
	var world := get_parent().get_node_or_null("World")
	if world == null or not world.has_method("get_nearest_interactable_plot"):
		return
	var plot = null
	if targeted_plot and is_instance_valid(targeted_plot) and targeted_plot.has_method("can_interact") and targeted_plot.can_interact() and global_position.distance_to(targeted_plot.global_position) <= 2.2:
		plot = targeted_plot
	else:
		plot = world.get_nearest_interactable_plot(global_position, 2.2)
	if plot and is_instance_valid(plot) and plot.has_method("get_prompt"):
		current_prompt = plot.get_prompt()
		if Input.is_action_just_pressed("interact") and plot.has_method("can_interact") and plot.can_interact():
			plot.interact(self)
			current_prompt = plot.get_prompt()

func _process(delta: float) -> void:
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
		var st: int = owner.get("state")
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

func _play_anim(anim_name: String) -> void:
	if not _anim:
		return
	var name := anim_name
	if not _anim.has_animation(name):
		for a in _anim.get_animation_list():
			if a.to_lower().contains(anim_name.to_lower()):
				name = a
				break
	if not _anim.has_animation(name):
		return
	var a := _anim.get_animation(name)
	if a:
		var nl := name.to_lower()
		if nl.contains("jumpstart"):
			a.loop_mode = Animation.LOOP_NONE
		else:
			a.loop_mode = Animation.LOOP_LINEAR
	if _anim.current_animation != name or not _anim.is_playing():
		_anim.play(name)

func _find_animation_player(node: Node) -> AnimationPlayer:
	if node is AnimationPlayer:
		return node
	for child in node.get_children():
		var found := _find_animation_player(child)
		if found:
			return found
	return null

func _build_character() -> void:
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
	# Auto-fit imported model in Visual-local space: feet at y=0, centered XZ, target height ~1.7m.
	inst.rotation = Vector3.ZERO
	inst.scale = Vector3.ONE
	inst.position = Vector3.ZERO
	var aabb := _combined_aabb_local(inst, visual)
	var size := aabb.size
	if size.y <= 0.001:
		return
	var target_h := 1.7
	var s := target_h / size.y
	inst.scale = Vector3.ONE * s
	aabb = _combined_aabb_local(inst, visual)
	var center := aabb.position + aabb.size * 0.5
	inst.position += Vector3(-center.x, -aabb.position.y, -center.z)

func _combined_aabb_local(node: Node, relative_to: Node3D) -> AABB:
	var found := false
	var result := AABB()
	var inv := relative_to.global_transform.affine_inverse()
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		var aabb := mi.get_aabb()
		if aabb.size.length() > 0.0001:
			var xf := inv * mi.global_transform
			var corners := [
				xf * aabb.position,
				xf * (aabb.position + Vector3(aabb.size.x, 0, 0)),
				xf * (aabb.position + Vector3(0, aabb.size.y, 0)),
				xf * (aabb.position + Vector3(0, 0, aabb.size.z)),
				xf * (aabb.position + Vector3(aabb.size.x, aabb.size.y, 0)),
				xf * (aabb.position + Vector3(aabb.size.x, 0, aabb.size.z)),
				xf * (aabb.position + Vector3(0, aabb.size.y, aabb.size.z)),
				xf * (aabb.position + aabb.size),
			]
			result = AABB(corners[0], Vector3.ZERO)
			for p in corners:
				result = result.expand(p)
			found = true
	for child in node.get_children():
		var child_aabb := _combined_aabb_local(child, relative_to)
		if child_aabb.size.length() <= 0.0001:
			continue
		if not found:
			result = child_aabb
			found = true
		else:
			result = result.merge(child_aabb)
	if not found:
		return AABB(Vector3.ZERO, Vector3.ZERO)
	return result
