import sys
path=r"D:\Opencode\Games\Fazenda\scripts\world.gd"
text=open(path,encoding='utf-8').read()
old='''	_build_flowers()
	if not Engine.is_editor_hint():
		harvest_count_changed.emit(harvest_count, harvest_goal)'''
new='''	_build_flowers()
	_build_bounds()
	if not Engine.is_editor_hint():
		harvest_count_changed.emit(harvest_count, harvest_goal)'''
if old not in text:
    print('missing'); sys.exit(1)
text=text.replace(old,new)
bounds='''
func _build_bounds() -> void:
	var limit := world_size * 0.5 - 0.8
	var h := 3.0
	var t := 0.6
	var walls := [
		[Vector3(0, h * 0.5, -limit), Vector3(world_size, h, t)],
		[Vector3(0, h * 0.5, limit), Vector3(world_size, h, t)],
		[Vector3(-limit, h * 0.5, 0), Vector3(t, h, world_size)],
		[Vector3(limit, h * 0.5, 0), Vector3(t, h, world_size)],
	]
	for i in range(walls.size()):
		var w = walls[i]
		var sb := StaticBody3D.new()
		sb.name = "MapBound_%d" % i
		sb.position = w[0]
		var col := CollisionShape3D.new()
		var shape := BoxShape3D.new()
		shape.size = w[1]
		col.shape = shape
		sb.add_child(col)
		add_child(sb)
'''
if text.endswith('\n'):
    text += bounds
else:
    text += '\n' + bounds
open(path,'w',encoding='utf-8',newline='\n').write(text)
print('ok')
