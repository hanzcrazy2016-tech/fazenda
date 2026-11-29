import sys
path=r"D:\Opencode\Games\Fazenda\scripts\player.gd"
text=open(path,encoding='utf-8').read()

old='''var cam_yaw: float = 0.0
var cam_pitch: float = -0.32'''
new='''const CAM_YAW_DEFAULT := 0.0
const CAM_PITCH_DEFAULT := -0.32
const CAM_DISTANCE_DEFAULT := 3.8

var cam_yaw: float = CAM_YAW_DEFAULT
var cam_pitch: float = CAM_PITCH_DEFAULT'''
if old in text:
    text=text.replace(old,new)
    print('vars ok')
else:
    print('vars not found')

old2='''func _ready() -> void:
	if not Engine.is_editor_hint():
		Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
	_build_character()
	cam_pivot.rotation.y = cam_yaw
	cam_pivot.rotation.x = cam_pitch
	if spring_arm:
		spring_arm.spring_length = 3.8
		spring_arm.collision_mask = 0'''
new2='''func _ready() -> void:
	if not Engine.is_editor_hint():
		Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
	_build_character()
	_reset_camera()

func _reset_camera() -> void:
	cam_yaw = CAM_YAW_DEFAULT
	cam_pitch = CAM_PITCH_DEFAULT
	if cam_pivot:
		cam_pivot.position = Vector3(0, 1.5, 0)
		cam_pivot.rotation = Vector3(cam_pitch, cam_yaw, 0)
	if spring_arm:
		spring_arm.spring_length = CAM_DISTANCE_DEFAULT
		spring_arm.collision_mask = 0
		spring_arm.position = Vector3.ZERO
		spring_arm.rotation = Vector3.ZERO'''
if old2 in text:
    text=text.replace(old2,new2)
    print('ready ok')
else:
    print('ready not found')

# Add reset key in unhandled input (R key)
old3='''	if event.is_action_pressed("ui_cancel"):
		if Input.get_mouse_mode() == Input.MOUSE_MODE_CAPTURED:
			Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		else:
			Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)'''
new3='''	if event.is_action_pressed("ui_cancel"):
		if Input.get_mouse_mode() == Input.MOUSE_MODE_CAPTURED:
			Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		else:
			Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_R:
		_reset_camera()'''
if old3 in text:
    text=text.replace(old3,new3)
    print('input ok')
else:
    print('input not found')

open(path,'w',encoding='utf-8',newline='\n').write(text)
