import sys
path=r"D:\Opencode\Games\Fazenda\scripts\player.gd"
text=open(path,encoding='utf-8').read()
old='''	if not is_on_floor():
		_play_anim("Jump")
		if _anim:
			_anim.speed_scale = 1.0

	move_and_slide()'''
new='''	if not is_on_floor():
		if velocity.y > 0.0:
			_play_anim("Jump")
		else:
			_play_anim("Fall")
		if _anim:
			_anim.speed_scale = 1.0

	move_and_slide()'''
if old not in text:
    print('not found')
else:
    open(path,'w',encoding='utf-8',newline='\n').write(text.replace(old,new))
    print('ok')
