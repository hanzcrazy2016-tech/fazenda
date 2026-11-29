import sys, re

# ---------- remove crosshair node, keep mechanics ----------
p = r"D:\Opencode\Games\Fazenda\scenes\Main.tscn"
t = open(p, encoding='utf-8').read()
start = t.index('[node name="Crosshair"')
end = t.index('[node name="TargetLabel"', start)
t = t[:start] + t[end:]
open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('crosshair removed')

# ---------- add collisions in world.gd ----------
p = r"D:\Opencode\Games\Fazenda\scripts\world.gd"
t = open(p, encoding='utf-8').read()

def insert_before(old, block, label):
    global t
    assert old in t, 'missing ' + label
    assert t.count(old) == 1, 'not unique ' + label
    t = t.replace(old, block + old)

insert_before('func _build_crate(origin: Vector3, s: float = 1.0) -> void:',
'''	# colisão do feno
	var sb := StaticBody3D.new()
	sb.position = origin
	sb.set_meta("display_name", "Feno")
	var col := CollisionShape3D.new()
	var shape := CylinderShape3D.new()
	shape.radius = 0.62
	shape.height = 1.0
	col.shape = shape
	col.position = Vector3(0, 0.58, 0)
	col.rotation = Vector3(0, 0, PI * 0.5)
	sb.add_child(col)
	add_child(sb)

''', 'hay')

insert_before('func _build_barrel(origin: Vector3) -> void:',
'''	# colisão da caixa
	var sb := StaticBody3D.new()
	sb.position = origin
	sb.scale = Vector3.ONE * s
	sb.set_meta("display_name", "Caixa")
	var col := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = Vector3(0.96, 0.96, 0.96)
	col.shape = shape
	col.position = Vector3(0, 0.46, 0)
	sb.add_child(col)
	add_child(sb)

''', 'crate')

insert_before('func _build_lamp(origin: Vector3) -> void:',
'''	# colisão do barril
	var sb := StaticBody3D.new()
	sb.position = origin
	sb.set_meta("display_name", "Barril")
	var col := CollisionShape3D.new()
	var shape := CylinderShape3D.new()
	shape.radius = 0.54
	shape.height = 1.0
	col.shape = shape
	col.position = Vector3(0, 0.5, 0)
	sb.add_child(col)
	add_child(sb)

''', 'barrel')

insert_before('func _build_cart(origin: Vector3) -> void:',
'''	# colisão da lâmpada
	var sb := StaticBody3D.new()
	sb.position = origin
	sb.set_meta("display_name", "Lâmpada")
	var col := CollisionShape3D.new()
	var shape := CylinderShape3D.new()
	shape.radius = 0.12
	shape.height = 2.0
	col.shape = shape
	col.position = Vector3(0, 1.0, 0)
	sb.add_child(col)
	add_child(sb)

''', 'lamp')

insert_before('func _build_scarecrow(origin: Vector3) -> void:',
'''	# colisão da carroça
	var sb := StaticBody3D.new()
	sb.position = origin
	sb.rotation.y = -0.35
	sb.set_meta("display_name", "Carroça")
	var col := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = Vector3(3.2, 1.1, 1.3)
	col.shape = shape
	col.position = Vector3(-0.3, 0.66, 0)
	sb.add_child(col)
	add_child(sb)

''', 'cart')

insert_before('func _build_rocks() -> void:',
'''	# colisão do espantalho
	var sb := StaticBody3D.new()
	sb.position = origin
	sb.set_meta("display_name", "Espantalho")
	var col := CollisionShape3D.new()
	var shape := CylinderShape3D.new()
	shape.radius = 0.16
	shape.height = 1.9
	col.shape = shape
	col.position = Vector3(0, 0.95, 0)
	sb.add_child(col)
	add_child(sb)

''', 'scarecrow')

old = '''	for r in rocks:
		_sphere(0.32, r[0], r[2], self, r[1], 7, 5)'''
new = '''	for r in rocks:
		_sphere(0.32, r[0], r[2], self, r[1], 7, 5)
		var sb := StaticBody3D.new()
		sb.position = r[0]
		sb.set_meta("display_name", "Pedra")
		var col := CollisionShape3D.new()
		var shape := SphereShape3D.new()
		shape.radius = 0.32
		col.shape = shape
		col.scale = r[1]
		sb.add_child(col)
		add_child(sb)'''
assert old in t, 'rocks'
t = t.replace(old, new)

open(p, 'w', encoding='utf-8', newline='\n').write(t)
print('world collisions ok')
