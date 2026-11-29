import sys
path=r"D:\Opencode\Games\Fazenda\scripts\player.gd"
text=open(path,encoding='utf-8').read()

# clamp
text=text.replace(
    'cam_pitch = clamp(cam_pitch, -1.55, 0.55)',
    'cam_pitch = clamp(cam_pitch, -1.55, 0.4)',
    1
)

# exports
text=text.replace(
'''@export var speed: float = 5.2
@export var run_speed: float = 8.5
@export var jump_velocity: float = 5.5
@export var rotation_speed: float = 10.0
@export var mouse_sensitivity: float = 0.003''',
'''@export var speed: float = 5.2
@export var run_speed: float = 8.5
@export var jump_velocity: float = 5.5
@export var jump_windup_time: float = 0.10
@export var rotation_speed: float = 10.0
@export var mouse_sensitivity: float = 0.003''',
1
)

# vars
text=text.replace(
'''var _model: Node3D
var _anim: AnimationPlayer''',
'''var _model: Node3D
var _anim: AnimationPlayer
var _jump_windup: float = 0.0
var _jump_pending: bool = false''',
1
)

# physics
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
	if not is_on_floor():
		velocity.y -= gravity * delta

	if _jump_pending:
		_jump_windup -= delta
		velocity.x = move_toward(velocity.x, 0.0, speed * 2.0 * delta)
		velocity.z = move_toward(velocity.z, 0.0, speed * 2.0 * delta)
		if not is_on_floor():
			_jump_pending = false
		elif _jump_windup <= 0.0:
			_jump_pending = false
			velocity.y = jump_velocity
		_play_anim("JumpStart")
		if _anim:
			_anim.speed_scale = 1.0
		move_and_slide()
		return

	if Input.is_action_just_pressed("jump") and is_on_floor():
		_jump_pending = true
		_jump_windup = jump_windup_time
		_play_anim("JumpStart")
		if _anim:
			_anim.speed_scale = 1.0
		velocity.x = move_toward(velocity.x, 0.0, speed)
		velocity.z = move_toward(velocity.z, 0.0, speed)
		move_and_slide()
		return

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
if old_phys not in text:
    print('phys not found')
    sys.exit(1)
text=text.replace(old_phys,new_phys)

# play_anim - don't force loop on JumpStart
old_play='''	var a := _anim.get_animation(name)
	if a:
		a.loop_mode = Animation.LOOP_LINEAR
	if _anim.current_animation != name or not _anim.is_playing():
		_anim.play(name)'''
new_play='''	var a := _anim.get_animation(name)
	if a:
		var nl := name.to_lower()
		if nl.contains("jumpstart"):
			a.loop_mode = Animation.LOOP_NONE
		else:
			a.loop_mode = Animation.LOOP_LINEAR
	if _anim.current_animation != name or not _anim.is_playing():
		_anim.play(name)'''
if old_play not in text:
    print('play not found')
    sys.exit(1)
text=text.replace(old_play,new_play)

open(path,'w',encoding='utf-8',newline='\n').write(text)
print('ok')
