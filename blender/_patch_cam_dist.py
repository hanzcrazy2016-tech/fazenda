import sys
path=r"D:\Opencode\Games\Fazenda\scripts\player.gd"
text=open(path,encoding='utf-8').read()
# Fix camera distance flipping by keeping spring arm local offset stable; issue is camera pivot/spring orientation?
# Simpler fix: ensure CameraPivot/SpringArm transform not affected and use spring_arm length fixed; also make visual rotation not influence camera distance.
# The reported issue usually from spring arm colliding or from pivot transform; we disabled collision. Another cause is CameraPivot being child of player and spring arm rotated - user said "vira camera pra tras fica em outra distancia".
# Add: spring_arm.spring_length = 3.8 in ready and keep current
old='''	cam_pivot.rotation.y = cam_yaw
	cam_pivot.rotation.x = cam_pitch'''
new='''	cam_pivot.rotation.y = cam_yaw
	cam_pivot.rotation.x = cam_pitch
	if spring_arm:
		spring_arm.spring_length = 3.8'''
if old in text:
    open(path,'w',encoding='utf-8',newline='\n').write(text.replace(old,new))
    print('ok')
else:
    print('not found')
