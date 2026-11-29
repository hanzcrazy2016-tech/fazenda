import sys
path=r"D:\Opencode\Games\Fazenda\scripts\player.gd"
text=open(path,encoding='utf-8').read()
old='''@onready var visual: Node3D = $Visual
@onready var cam_pivot: Node3D = $CameraPivot'''
new='''@onready var visual: Node3D = $Visual
@onready var cam_pivot: Node3D = $CameraPivot
@onready var spring_arm: SpringArm3D = $CameraPivot/SpringArm3D'''
if old not in text:
    print('not found')
    sys.exit(1)
text=text.replace(old,new)

old2='''func _ready() -> void:
	if not Engine.is_editor_hint():
		Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
	_build_character()
	cam_pivot.rotation.y = cam_yaw
	cam_pivot.rotation.x = cam_pitch'''
new2='''func _ready() -> void:
	if not Engine.is_editor_hint():
		Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
	_build_character()
	_setup_camera_collision()
	cam_pivot.rotation.y = cam_yaw
	cam_pivot.rotation.x = cam_pitch'''
if old2 not in text:
    print('not found2')
    sys.exit(1)
text=text.replace(old2,new2)

old3='''func _fit_model(inst: Node3D) -> void:'''
new3='''func _setup_camera_collision() -> void:
	if spring_arm == null:
		return
	spring_arm.collision_mask = 1
	var shape := SphereShape3D.new()
	shape.radius = 0.25
	spring_arm.shape = shape
	spring_arm.add_excluded_object(get_rid())

func _fit_model(inst: Node3D) -> void:'''
if old3 not in text:
    print('not found3')
    sys.exit(1)
text=text.replace(old3,new3)

open(path,'w',encoding='utf-8',newline='\n').write(text)
print('ok')
