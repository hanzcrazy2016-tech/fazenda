import sys, re

# --- project.godot: add jump and run actions ---
p = r"D:\Opencode\Games\Fazenda\project.godot"
text = open(p, encoding='utf-8').read()
addition = '''

jump={
"deadzone": 0.5,
"events": [Object(InputEventKey,"resource_local_to_scene":false,"resource_name":"","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":32,"key_label":0,"unicode":32,"location":0,"echo":false,"script":null)
]
}
run={
"deadzone": 0.5,
"events": [Object(InputEventKey,"resource_local_to_scene":false,"resource_name":"","device":-1,"window_id":0,"alt_pressed":false,"shift_pressed":false,"ctrl_pressed":false,"meta_pressed":false,"pressed":false,"keycode":0,"physical_keycode":4194325,"key_label":0,"unicode":0,"location":0,"echo":false,"script":null)
]
}'''
if 'jump={' not in text:
    # append to end of file (after move_right block)
    text = text.rstrip() + addition + '\n'
    open(p, 'w', encoding='utf-8', newline='\n').write(text)
    print('project ok')
else:
    print('project has jump')

# --- player.gd ---
p = r"D:\Opencode\Games\Fazenda\scripts\player.gd"
text = open(p, encoding='utf-8').read()

old = '''@export var speed: float = 5.2
@export var rotation_speed: float = 10.0
@export var mouse_sensitivity: float = 0.003'''
new = '''@export var speed: float = 5.2
@export var run_speed: float = 8.5
@export var jump_velocity: float = 5.5
@export var rotation_speed: float = 10.0
@export var mouse_sensitivity: float = 0.003'''
if old in text:
    text = text.replace(old, new)
    print('exports ok')
else:
    print('exports not found')

old2 = '''func _physics_process(delta: float) -> void:
	if Engine.is_editor_hint():
		return
	if not is_on_floor():
		velocity.y -= gravity * delta

	var input_dir := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var direction := (transform.basis * Vector3(input_dir.x, 0, input_dir.y))
	direction = direction.rotated(Vector3.UP, cam_pivot.global_rotation.y)
	direction.y = 0.0
	if direction.length() > 0.001:
		direction = direction.normalized()
		velocity.x = direction.x * speed
		velocity.z = direction.z * speed
		var target_rot := atan2(direction.x, direction.z)
		visual.rotation.y = lerp_angle(visual.rotation.y, target_rot, rotation_speed * delta)
		_play_anim("Walk")
	else:
		velocity.x = move_toward(velocity.x, 0.0, speed)
		velocity.z = move_toward(velocity.z, 0.0, speed)
		_play_anim("Idle")

	move_and_slide()'''
new2 = '''func _physics_process(delta: float) -> void:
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
		_play_anim("Walk")
		if _anim and _anim.current_animation.to_lower().contains("walk"):
			_anim.speed_scale = 1.45 if is_running else 1.0
	else:
		velocity.x = move_toward(velocity.x, 0.0, current_speed)
		velocity.z = move_toward(velocity.z, 0.0, current_speed)
		_play_anim("Idle")
		if _anim:
			_anim.speed_scale = 1.0

	if not is_on_floor() and _anim:
		# Keep walk/idle playing during jump for now; simple fallback
		pass

	move_and_slide()'''
if old2 in text:
    text = text.replace(old2, new2)
    print('physics ok')
else:
    print('physics not found')

open(p, 'w', encoding='utf-8', newline='\n').write(text)

# --- Main.tscn hint ---
p = r"D:\Opencode\Games\Fazenda\scenes\Main.tscn"
text = open(p, encoding='utf-8').read()
text = text.replace('WASD: andar | Mouse: girar camera | Esc: soltar mouse', 'WASD: andar | Shift: correr | Espaço: pular | Mouse: câmera | Esc: soltar mouse', 1)
open(p, 'w', encoding='utf-8', newline='\n').write(text)
print('hint ok')
