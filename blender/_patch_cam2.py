import sys
path=r"D:\Opencode\Games\Fazenda\scripts\player.gd"
text=open(path,encoding='utf-8').read()
# remove spring_arm onready if needed? keep it fine
old='		cam_pitch = clamp(cam_pitch, -1.55, 1.2)'
new='		cam_pitch = clamp(cam_pitch, -1.55, 0.15)'
if old in text:
    text=text.replace(old,new)
    print('ok')
else:
    print('not found')
open(path,'w',encoding='utf-8',newline='\n').write(text)

# remove collision setup
path=r"D:\Opencode\Games\Fazenda\scripts\player.gd"
text=open(path,encoding='utf-8').read()
text=text.replace('\t_setup_camera_collision()\n','')
old2='''func _setup_camera_collision() -> void:
	if spring_arm == null:
		return
	spring_arm.collision_mask = 1
	var shape := SphereShape3D.new()
	shape.radius = 0.25
	spring_arm.shape = shape
	spring_arm.add_excluded_object(get_rid())

'''
if old2 in text:
    text=text.replace(old2,'')
    print('ok2')
open(path,'w',encoding='utf-8',newline='\n').write(text)
