import sys
path=r"D:\Opencode\Games\Fazenda\scripts\player.gd"
text=open(path,encoding='utf-8').read()

old_exports='''@export var speed: float = 5.2
@export var run_speed: float = 8.5
@export var jump_velocity: float = 5.5
@export var rotation_speed: float = 10.0
@export var mouse_sensitivity: float = 0.003'''
new_exports='''@export var speed: float = 5.2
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
@export var stamina_recover: float = 22.0'''
if old_exports not in text: print('exports missing'); sys.exit(1)
text=text.replace(old_exports,new_exports)

old_vars='''var walk_t: float = 0.0
var idle_t: float = 0.0
var _model: Node3D
var _anim: AnimationPlayer'''
new_vars='''var walk_t: float = 0.0
var idle_t: float = 0.0
var stamina: float = 100.0
var coyote_timer: float = 0.0
var jump_buffer_timer: float = 0.0
var was_on_floor: bool = false
var _model: Node3D
var _anim: AnimationPlayer'''
if old_vars not in text: print('vars missing'); sys.exit(1)
text=text.replace(old_vars,new_vars)

old_ready='''func _ready() -> void:
	if not Engine.is_editor_hint():
		Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
	_build_character()
	_reset_camera()'''
new_ready='''func _ready() -> void:
	stamina = max_stamina
	if not Engine.is_editor_hint():
		Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
	_build_character()
	_reset_camera()

func get_stamina() -> float:
	return stamina

func get_max_stamina() -> float:
	return max_stamina'''
if old_ready not in text: print('ready missing'); sys.exit(1)
text=text.replace(old_ready,new_ready)

old_phys='''func _physics_process(delta: float) -> void:
	if Engine.is_editor_hint():
		return
	if not is_on_floor():
		velocity.y -= gravity * delta

	if Input.is_action_just_pressed("jump") and is_on_floor():
		velocity.y = jump_velocity

	var input_dir := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var direction := (transform.basis * Vector3(input_dir.x, 0, input_dir.y))
	direction = direction.rotated(Vector3.UP, cam_pivot.global_rotation.y)
	direction.y = 0.0
	var is_running := Input.is_action_pressed("run")
	var current_speed := run_speed if is_running else speed
	if direction.length() > 0.001:
		direction = direction.normalized()
		velocity.x = direction.x * current_speed
		velocity.z = direction.z * current_speed
		var target_rot := atan2(direction.x, direction.z)
		visual.rotation.y = lerp_angle(visual.rotation.y, target_rot, rotation_speed * delta)
		if is_on_floor():
			if is_running:
				_play_anim("Run")
			else:
				_play_anim("Walk")
			if _anim:
				_anim.speed_scale = 1.0
	else:
		velocity.x = move_toward(velocity.x, 0.0, current_speed)
		velocity.z = move_toward(velocity.z, 0.0, current_speed)
		if is_on_floor():
			_play_anim("Idle")
			if _anim:
				_anim.speed_scale = 1.0

	if not is_on_floor():
		if velocity.y > 0.0:
			_play_anim("Jump")
		else:
			_play_anim("Fall")
		if _anim:
			_anim.speed_scale = 1.0

	move_and_slide()'''
new_phys='''func _physics_process(delta: float) -> void:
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

	was_on_floor = on_floor
	move_and_slide()'''
if old_phys not in text: print('phys missing'); sys.exit(1)
text=text.replace(old_phys,new_phys)

open(path,'w',encoding='utf-8',newline='\n').write(text)
print('ok')
