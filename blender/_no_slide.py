import sys
path=r"D:\Opencode\Games\Fazenda\scripts\player.gd"
text=open(path,encoding='utf-8').read()
old='''	var accel_rate := acceleration if moving else deceleration
	if not on_floor:
		accel_rate *= air_control
	velocity.x = move_toward(velocity.x, target_vel.x, accel_rate * delta)
	velocity.z = move_toward(velocity.z, target_vel.z, accel_rate * delta)'''
new='''	var accel_rate := acceleration if moving else deceleration
	if not on_floor:
		accel_rate *= air_control
	elif not moving:
		# parada imediata no chão para evitar deslizada
		velocity.x = 0.0
		velocity.z = 0.0
		accel_rate = 0.0
	if accel_rate > 0.0:
		velocity.x = move_toward(velocity.x, target_vel.x, accel_rate * delta)
		velocity.z = move_toward(velocity.z, target_vel.z, accel_rate * delta)'''
if old not in text:
    print('missing'); sys.exit(1)
open(path,'w',encoding='utf-8',newline='\n').write(text.replace(old,new))
print('ok')
