import sys
path=r"D:\Opencode\Games\Fazenda\scripts\player.gd"
text=open(path,encoding='utf-8').read()
old='''func _play_anim(anim_name: String) -> void:
	if not _anim:
		return
	# try common names
	var name := anim_name
	if not _anim.has_animation(name):
		for a in _anim.get_animation_list():
			if a.to_lower().contains(anim_name.to_lower()):
				name = a
				break
	if _anim.has_animation(name) and _anim.current_animation != name:
		_anim.play(name)'''
new='''func _play_anim(anim_name: String) -> void:
	if not _anim:
		return
	var name := anim_name
	if not _anim.has_animation(name):
		for a in _anim.get_animation_list():
			if a.to_lower().contains(anim_name.to_lower()):
				name = a
				break
	if not _anim.has_animation(name):
		return
	var a := _anim.get_animation(name)
	if a:
		a.loop_mode = Animation.LOOP_LINEAR
	if _anim.current_animation != name or not _anim.is_playing():
		_anim.play(name)'''
if old not in text:
    print('not found')
else:
    open(path,'w',encoding='utf-8',newline='\n').write(text.replace(old,new))
    print('ok')
