import sys
path = r"D:\Opencode\Games\Fazenda\scripts\player.gd"
text = open(path, encoding="utf-8").read()
old = """func _combined_aabb(node: Node) -> AABB:
	var found := false
	var result := AABB()
	if node is VisualInstance3D:
		var vi := node as VisualInstance3D
		result = vi.global_transform * vi.get_aabb()
		found = true
	for child in node.get_children():
		var child_aabb := _combined_aabb(child)
		if child_aabb.size.length() <= 0.0001:
			continue
		if not found:
			result = child_aabb
			found = true
		else:
			result = result.merge(child_aabb)
	if not found:
		return AABB(Vector3.ZERO, Vector3.ZERO)
	return result"""
new = """func _combined_aabb(node: Node) -> AABB:
	var found := false
	var result := AABB()
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		var aabb := mi.get_aabb()
		if aabb.size.length() > 0.0001:
			var xf := mi.global_transform
			var p0 := xf * aabb.position
			var p1 := xf * (aabb.position + Vector3(aabb.size.x, 0, 0))
			var p2 := xf * (aabb.position + Vector3(0, aabb.size.y, 0))
			var p3 := xf * (aabb.position + Vector3(0, 0, aabb.size.z))
			var p4 := xf * (aabb.position + Vector3(aabb.size.x, aabb.size.y, 0))
			var p5 := xf * (aabb.position + Vector3(aabb.size.x, 0, aabb.size.z))
			var p6 := xf * (aabb.position + Vector3(0, aabb.size.y, aabb.size.z))
			var p7 := xf * (aabb.position + aabb.size)
			result = AABB(p0, Vector3.ZERO)
			for p in [p1,p2,p3,p4,p5,p6,p7]:
				result = result.expand(p)
			found = true
	for child in node.get_children():
		var child_aabb := _combined_aabb(child)
		if child_aabb.size.length() <= 0.0001:
			continue
		if not found:
			result = child_aabb
			found = true
		else:
			result = result.merge(child_aabb)
	if not found:
		return AABB(Vector3.ZERO, Vector3.ZERO)
	return result"""
if old not in text:
    print('not found'); sys.exit(1)
open(path,'w',encoding='utf-8',newline='\n').write(text.replace(old,new))
print('ok')
