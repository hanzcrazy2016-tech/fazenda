import sys
path = r"D:\Opencode\Games\Fazenda\scripts\player.gd"
text = open(path, encoding="utf-8").read()
old = """	inst.rotation = Vector3(0, PI, 0)
	inst.scale = Vector3.ONE
	inst.position = Vector3.ZERO
	var aabb := _combined_aabb_local(inst, visual)
	var size := aabb.size
	if size.y <= 0.001:
		return
	var target_h := 1.7
	var s := target_h / size.y
	inst.scale = Vector3.ONE * s
	aabb = _combined_aabb_local(inst, visual)
	var center := aabb.position + aabb.size * 0.5
	inst.position += Vector3(-center.x, -aabb.position.y, -center.z)"""
new = """	inst.rotation = Vector3.ZERO
	inst.scale = Vector3.ONE
	inst.position = Vector3.ZERO
	var aabb := _combined_aabb_local(inst, visual)
	var size := aabb.size
	if size.y <= 0.001:
		return
	var target_h := 1.7
	var s := target_h / size.y
	inst.scale = Vector3.ONE * s
	aabb = _combined_aabb_local(inst, visual)
	var center := aabb.position + aabb.size * 0.5
	inst.position += Vector3(-center.x, -aabb.position.y, -center.z)"""
if old not in text:
    print('not found'); sys.exit(1)
open(path,'w',encoding='utf-8',newline='\n').write(text.replace(old,new))
print('ok')
