import sys
path=r"D:\Opencode\Games\Fazenda\scripts\world.gd"
text=open(path,encoding='utf-8').read()

# fence collision: add a static body with box segments for each rail
old_fence='''func _build_fence() -> void:
	var fence := Node3D.new()
	fence.name = "Fence"
	add_child(fence)
	var min_x := -13.0
	var max_x := 13.0
	var min_z := -12.0
	var max_z := 12.0
	var step := 2.2
	var gate_z := 4.4
	var x := min_x
	while x <= max_x:
		_post(Vector3(x, 0, min_z), fence)
		if abs(x) > 1.8:
			_post(Vector3(x, 0, max_z), fence)
		x += step
	var z := min_z
	while z <= max_z:
		_post(Vector3(min_x, 0, z), fence)
		_post(Vector3(max_x, 0, z), fence)
		z += step
	var wood := Color(0.62, 0.45, 0.28)
	var wood_dark := Color(0.52, 0.37, 0.23)
	_rail(Vector3(min_x, 0, min_z), Vector3(max_x, 0, min_z), wood, wood_dark, fence)
	_rail(Vector3(min_x, 0, max_z), Vector3(-2.2, 0, max_z), wood, wood_dark, fence)
	_rail(Vector3(2.2, 0, max_z), Vector3(max_x, 0, max_z), wood, wood_dark, fence)
	_rail(Vector3(min_x, 0, min_z), Vector3(min_x, 0, max_z), wood, wood_dark, fence)
	_rail(Vector3(max_x, 0, min_z), Vector3(max_x, 0, max_z), wood, wood_dark, fence)
	# gate posts
	_post(Vector3(-2.2, 0, max_z), fence)
	_post(Vector3(2.2, 0, max_z), fence)'''
new_fence='''func _build_fence() -> void:
	var fence := Node3D.new()
	fence.name = "Fence"
	add_child(fence)
	var min_x := -13.0
	var max_x := 13.0
	var min_z := -12.0
	var max_z := 12.0
	var step := 2.2
	var x := min_x
	while x <= max_x:
		_post(Vector3(x, 0, min_z), fence)
		if abs(x) > 1.8:
			_post(Vector3(x, 0, max_z), fence)
		x += step
	var z := min_z
	while z <= max_z:
		_post(Vector3(min_x, 0, z), fence)
		_post(Vector3(max_x, 0, z), fence)
		z += step
	var wood := Color(0.62, 0.45, 0.28)
	var wood_dark := Color(0.52, 0.37, 0.23)
	_rail(Vector3(min_x, 0, min_z), Vector3(max_x, 0, min_z), wood, wood_dark, fence)
	_rail(Vector3(min_x, 0, max_z), Vector3(-2.2, 0, max_z), wood, wood_dark, fence)
	_rail(Vector3(2.2, 0, max_z), Vector3(max_x, 0, max_z), wood, wood_dark, fence)
	_rail(Vector3(min_x, 0, min_z), Vector3(min_x, 0, max_z), wood, wood_dark, fence)
	_rail(Vector3(max_x, 0, min_z), Vector3(max_x, 0, max_z), wood, wood_dark, fence)
	# gate posts
	_post(Vector3(-2.2, 0, max_z), fence)
	_post(Vector3(2.2, 0, max_z), fence)
	# collisions
	_fence_collision(Vector3(0, 0, min_z), Vector3(max_x - min_x, 1.3, 0.3))
	_fence_collision(Vector3(min_x, 0, 0), Vector3(0.3, 1.3, max_z - min_z))
	_fence_collision(Vector3(max_x, 0, 0), Vector3(0.3, 1.3, max_z - min_z))
	_fence_collision(Vector3((min_x + -2.2) * 0.5, 0, max_z), Vector3((-2.2 - min_x), 1.3, 0.3))
	_fence_collision(Vector3((2.2 + max_x) * 0.5, 0, max_z), Vector3((max_x - 2.2), 1.3, 0.3))

func _fence_collision(center: Vector3, size: Vector3) -> void:
	var sb := StaticBody3D.new()
	sb.position = center
	var col := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = size
	col.shape = shape
	col.position = Vector3(0, size.y * 0.5, 0)
	sb.add_child(col)
	add_child(sb)'''
if old_fence not in text:
    print('fence not found')
    sys.exit(1)
text=text.replace(old_fence,new_fence)

# tree collision
old_tree='''func _tree(pos: Vector3, s: float = 1.0, tall: bool = false) -> void:
	var t := Node3D.new()
	t.position = pos
	t.scale = Vector3.ONE * s
	add_child(t)
	var trunk := Color(0.45, 0.30, 0.18)
	var leaf1 := Color(0.20, 0.48, 0.23)
	var leaf2 := Color(0.27, 0.58, 0.27)
	var leaf3 := Color(0.35, 0.70, 0.33)
	var h := 1.7 if tall else 1.4
	_cyl(0.17, 0.28, h, Vector3(0, h * 0.5, 0), trunk, t, 8)
	_cyl(0.1, 0.14, 0.7, Vector3(0.25, h * 0.55, 0), trunk, t, 6, Vector3(0, 0, -0.7))
	_cyl(0.0, 1.35, 1.45, Vector3(0, h + 0.35, 0), leaf1, t, 8)
	_cyl(0.0, 1.08, 1.3, Vector3(0, h + 1.15, 0), leaf2, t, 8)
	_cyl(0.0, 0.76, 1.1, Vector3(0, h + 1.85, 0), leaf3, t, 7)
	_sphere(0.22, Vector3(0.5, h + 0.55, 0.25), leaf2, t, Vector3(1,0.8,1), 6, 4)
	_sphere(0.18, Vector3(-0.45, h + 1.2, -0.2), leaf3, t, Vector3(1,0.8,1), 6, 4)'''
new_tree='''func _tree(pos: Vector3, s: float = 1.0, tall: bool = false) -> void:
	var t := Node3D.new()
	t.position = pos
	t.scale = Vector3.ONE * s
	add_child(t)
	var trunk := Color(0.45, 0.30, 0.18)
	var leaf1 := Color(0.20, 0.48, 0.23)
	var leaf2 := Color(0.27, 0.58, 0.27)
	var leaf3 := Color(0.35, 0.70, 0.33)
	var h := 1.7 if tall else 1.4
	_cyl(0.17, 0.28, h, Vector3(0, h * 0.5, 0), trunk, t, 8)
	_cyl(0.1, 0.14, 0.7, Vector3(0.25, h * 0.55, 0), trunk, t, 6, Vector3(0, 0, -0.7))
	_cyl(0.0, 1.35, 1.45, Vector3(0, h + 0.35, 0), leaf1, t, 8)
	_cyl(0.0, 1.08, 1.3, Vector3(0, h + 1.15, 0), leaf2, t, 8)
	_cyl(0.0, 0.76, 1.1, Vector3(0, h + 1.85, 0), leaf3, t, 7)
	_sphere(0.22, Vector3(0.5, h + 0.55, 0.25), leaf2, t, Vector3(1,0.8,1), 6, 4)
	_sphere(0.18, Vector3(-0.45, h + 1.2, -0.2), leaf3, t, Vector3(1,0.8,1), 6, 4)

	var sb := StaticBody3D.new()
	t.add_child(sb)
	var col := CollisionShape3D.new()
	var shape := CylinderShape3D.new()
	shape.radius = 0.32
	shape.height = h + 0.5
	col.shape = shape
	col.position = Vector3(0, (h + 0.5) * 0.5, 0)
	sb.add_child(col)'''
if old_tree not in text:
    print('tree not found')
    sys.exit(1)
text=text.replace(old_tree,new_tree)

open(path,'w',encoding='utf-8',newline='\n').write(text)
print('ok')
