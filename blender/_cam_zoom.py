import sys
path=r"D:\Opencode\Games\Fazenda\scripts\player.gd"
text=open(path,encoding='utf-8').read()

old_const='''const CAM_YAW_DEFAULT := 0.0
const CAM_PITCH_DEFAULT := -0.32
const CAM_DISTANCE_DEFAULT := 3.8'''
new_const='''const CAM_YAW_DEFAULT := 0.0
const CAM_PITCH_DEFAULT := -0.32
const CAM_DISTANCE_DEFAULT := 3.8
const CAM_ZOOM_MIN := 1.8
const CAM_ZOOM_MAX := 7.0
const CAM_ZOOM_STEP := 0.4'''
if old_const not in text: print('missing const'); sys.exit(1)
text=text.replace(old_const,new_const)

old_ready='''func _ready() -> void:
	stamina = max_stamina
	if not Engine.is_editor_hint():
		Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
	_build_character()
	_reset_camera()'''
new_ready='''func _ready() -> void:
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
		spring_arm.rotation = Vector3.ZERO'''
if old_ready not in text: print('missing ready'); sys.exit(1)
text=text.replace(old_ready,new_ready)

old_reset='''func _reset_camera() -> void:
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
'''
if old_reset not in text: print('missing reset'); sys.exit(1)
text=text.replace(old_reset,'')

old_input='''	if event.is_action_pressed("ui_cancel"):
		if Input.get_mouse_mode() == Input.MOUSE_MODE_CAPTURED:
			Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		else:
			Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_R:
		_reset_camera()'''
new_input='''	if event is InputEventMouseButton and event.pressed and spring_arm:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP:
			spring_arm.spring_length = clamp(spring_arm.spring_length - CAM_ZOOM_STEP, CAM_ZOOM_MIN, CAM_ZOOM_MAX)
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			spring_arm.spring_length = clamp(spring_arm.spring_length + CAM_ZOOM_STEP, CAM_ZOOM_MIN, CAM_ZOOM_MAX)
	if event.is_action_pressed("ui_cancel"):
		if Input.get_mouse_mode() == Input.MOUSE_MODE_CAPTURED:
			Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		else:
			Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)'''
if old_input not in text: print('missing input'); sys.exit(1)
text=text.replace(old_input,new_input)

open(path,'w',encoding='utf-8',newline='\n').write(text)
print('ok')
