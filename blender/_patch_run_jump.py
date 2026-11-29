import sys
path=r"D:\Opencode\Games\Fazenda\scripts\player.gd"
text=open(path,encoding='utf-8').read()

old='''	var is_running := Input.is_action_pressed("run")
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
new='''	var is_running := Input.is_action_pressed("run")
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
		_play_anim("Jump")
		if _anim:
			_anim.speed_scale = 1.0

	move_and_slide()'''
if old not in text:
    print('not found')
    sys.exit(1)
open(path,'w',encoding='utf-8',newline='\n').write(text.replace(old,new))
print('ok')
