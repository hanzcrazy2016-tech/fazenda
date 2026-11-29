@tool
extends Node3D

@export var world_size: float = 48.0
@export var harvest_goal: int = 3

var harvest_count: int = 0
var plots: Array = []

signal harvest_count_changed(count: int, goal: int)

func _ready() -> void:
	_rebuild()

func _rebuild() -> void:
	plots.clear()
	harvest_count = 0
	for c in get_children():
		c.free()
	_build_ground()
	_build_paths()
	_build_farm_plots()
	_build_house(Vector3(-6.8, 0, -4.8))
	_build_barn(Vector3(7.8, 0, -5.8))
	_build_windmill(Vector3(-11.5, 0, -2.0))
	_build_fence()
	_build_trees()
	_build_props()
	_build_rocks()
	_build_flowers()
	_build_bounds()
	if not Engine.is_editor_hint():
		harvest_count_changed.emit(harvest_count, harvest_goal)

func _mat(color: Color, roughness: float = 0.88, metallic: float = 0.0, emission: Color = Color.BLACK, emission_energy: float = 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = roughness
	m.metallic = metallic
	if emission_energy > 0.0:
		m.emission_enabled = true
		m.emission = emission
		m.emission_energy_multiplier = emission_energy
	return m

func _box(size: Vector3, pos: Vector3, color: Color, parent: Node3D = self, rot := Vector3.ZERO, roughness: float = 0.88, emission: Color = Color.BLACK, emission_energy: float = 0.0) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	mi.mesh = mesh
	mi.position = pos
	mi.rotation = rot
	mi.material_override = _mat(color, roughness, 0.0, emission, emission_energy)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	parent.add_child(mi)
	return mi

func _cyl(top_r: float, bot_r: float, h: float, pos: Vector3, color: Color, parent: Node3D = self, segments: int = 8, rot := Vector3.ZERO, roughness: float = 0.88) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var mesh := CylinderMesh.new()
	mesh.top_radius = top_r
	mesh.bottom_radius = bot_r
	mesh.height = h
	mesh.radial_segments = segments
	mesh.rings = 1
	mi.mesh = mesh
	mi.position = pos
	mi.rotation = rot
	mi.material_override = _mat(color, roughness)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	parent.add_child(mi)
	return mi

func _sphere(radius: float, pos: Vector3, color: Color, parent: Node3D = self, scale := Vector3.ONE, segments: int = 8, rings: int = 6, roughness: float = 0.88, emission: Color = Color.BLACK, emission_energy: float = 0.0) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var mesh := SphereMesh.new()
	mesh.radius = radius
	mesh.height = radius * 2.0
	mesh.radial_segments = segments
	mesh.rings = rings
	mi.mesh = mesh
	mi.position = pos
	mi.scale = scale
	mi.material_override = _mat(color, roughness, 0.0, emission, emission_energy)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	parent.add_child(mi)
	return mi

func _prism(size: Vector3, pos: Vector3, color: Color, parent: Node3D = self, rot := Vector3.ZERO) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var mesh := PrismMesh.new()
	mesh.size = size
	mi.mesh = mesh
	mi.position = pos
	mi.rotation = rot
	mi.material_override = _mat(color)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	parent.add_child(mi)
	return mi

func _build_ground() -> void:
	var ground := _box(Vector3(world_size, 1.2, world_size), Vector3(0, -0.6, 0), Color(0.30, 0.55, 0.25))
	ground.name = "Ground"
	# grass variation
	var patches := [
		[Vector3(-10, 0.01, 7), 0.12, Vector3(6,0.05,4.5)],
		[Vector3(12, 0.01, 8), -0.2, Vector3(5,0.05,5.5)],
		[Vector3(-12, 0.01, -9), 0.35, Vector3(7,0.05,4)],
		[Vector3(10, 0.01, -10), -0.15, Vector3(5.5,0.05,4.5)],
		[Vector3(0, 0.01, 10), 0.4, Vector3(6,0.05,3.5)],
	]
	for p in patches:
		_box(p[2], p[0] + Vector3(0, 0.02, 0), Color(0.26, 0.50, 0.22), self, Vector3(0, p[1], 0))
	# soil field
	_box(Vector3(12.5, 0.14, 10.0), Vector3(5.6, 0.03, 2.5), Color(0.40, 0.29, 0.19))
	_box(Vector3(12.0, 0.05, 9.5), Vector3(5.6, 0.10, 2.5), Color(0.46, 0.34, 0.23))
	# field border
	_box(Vector3(12.8, 0.12, 0.25), Vector3(5.6, 0.08, -2.35), Color(0.50, 0.36, 0.23))
	_box(Vector3(12.8, 0.12, 0.25), Vector3(5.6, 0.08, 7.35), Color(0.50, 0.36, 0.23))
	_box(Vector3(0.25, 0.12, 10.0), Vector3(-0.75, 0.08, 2.5), Color(0.50, 0.36, 0.23))
	_box(Vector3(0.25, 0.12, 10.0), Vector3(11.95, 0.08, 2.5), Color(0.50, 0.36, 0.23))

	var sb := StaticBody3D.new()
	sb.name = "GroundCollision"
	var col := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = Vector3(world_size, 2.0, world_size)
	col.shape = shape
	col.position = Vector3(0, -1.0, 0)
	sb.add_child(col)
	add_child(sb)

func _build_paths() -> void:
	var dirt := Color(0.58, 0.50, 0.39)
	var dirt_dark := Color(0.52, 0.44, 0.34)
	_box(Vector3(2.8, 0.08, 18), Vector3(-1.4, 0.04, 2.0), dirt)
	_box(Vector3(5.0, 0.08, 2.6), Vector3(-3.4, 0.04, -1.8), dirt)
	_box(Vector3(2.2, 0.08, 5.5), Vector3(3.0, 0.04, -3.0), dirt_dark)
	# stepping stones
	var stones := [Vector3(-1.4,0.07,4.5), Vector3(-1.0,0.07,3.2), Vector3(-1.7,0.07,2.0), Vector3(-1.2,0.07,0.8)]
	for s in stones:
		_cyl(0.28, 0.32, 0.08, s, Color(0.62, 0.60, 0.56), self, 7)

func _build_farm_plots() -> void:
	var base := Vector3(2.6, 0.1, -0.6)
	var kinds := [0, 1, 2, 3, 0, 1, 2, 3, 0, 1, 2, 3] # 0 milho, 1 feijão, 2 alface, 3 tomate
	for row in range(3):
		for col in range(4):
			var idx := row * 4 + col
			var pos := base + Vector3(col * 1.75, 0, row * 1.85)
			_spawn_plot(pos, kinds[idx])

func _spawn_plot(pos: Vector3, kind: int) -> void:
	var plot_script = load("res://scripts/plot.gd")
	if plot_script == null:
		return
	var plot = Node3D.new()
	plot.set_script(plot_script)
	plot.position = pos
	plot.name = "Plot_%d" % plots.size()
	add_child(plot)
	if plot.has_method("setup"):
		plot.setup(kind)
	if plot.has_signal("harvested") and not plot.harvested.is_connected(_on_plot_harvested):
		plot.harvested.connect(_on_plot_harvested)
	plots.append(plot)

func _on_plot_harvested() -> void:
	harvest_count += 1
	harvest_count_changed.emit(harvest_count, harvest_goal)

func get_harvest_progress() -> Vector2i:
	return Vector2i(harvest_count, harvest_goal)

func get_nearest_interactable_plot(global_pos: Vector3, max_dist: float = 2.2) -> Node3D:
	var nearest: Node3D = null
	var best := max_dist
	for p in plots:
		if not is_instance_valid(p):
			continue
		var d := global_pos.distance_to(p.global_position)
		if d <= best and p.has_method("is_player_near") and p.is_player_near():
			best = d
			nearest = p
	return nearest

func _build_house(origin: Vector3) -> void:
	var house := Node3D.new()
	house.name = "House"
	house.position = origin
	add_child(house)

	var wall := Color(0.94, 0.87, 0.75)
	var wall_shadow := Color(0.86, 0.78, 0.66)
	var wood := Color(0.46, 0.31, 0.20)
	var wood_light := Color(0.56, 0.40, 0.26)
	var roof := Color(0.68, 0.24, 0.20)
	var roof_dark := Color(0.54, 0.18, 0.16)
	var stone := Color(0.54, 0.50, 0.46)

	# foundation / porch base
	_box(Vector3(6.6, 0.5, 5.4), Vector3(0, 0.25, 0), stone, house)
	_box(Vector3(6.8, 0.08, 5.6), Vector3(0, 0.52, 0), Color(0.60, 0.55, 0.50), house)
	# walls
	_box(Vector3(5.8, 2.8, 4.6), Vector3(0, 1.9, 0), wall, house)
	_box(Vector3(5.85, 0.3, 4.65), Vector3(0, 0.67, 0), wall_shadow, house)
	# timber frame
	for sx in [-2.85, 2.85]:
		for sz in [-2.25, 2.25]:
			_box(Vector3(0.2, 2.9, 0.2), Vector3(sx, 1.9, sz), wood, house)
	for sx in [-2.85, 0.0, 2.85]:
		_box(Vector3(0.14, 2.8, 0.14), Vector3(sx, 1.9, 2.25), wood_light, house)
	_box(Vector3(6.0, 0.2, 0.22), Vector3(0, 3.24, 2.32), wood, house)
	_box(Vector3(6.0, 0.16, 0.22), Vector3(0, 1.2, 2.32), wood, house)

	# roof
	_prism(Vector3(6.8, 2.1, 5.8), Vector3(0, 4.25, 0), roof, house)
	_prism(Vector3(6.4, 1.75, 5.4), Vector3(0, 4.18, 0), roof_dark, house)
	_box(Vector3(7.2, 0.14, 6.2), Vector3(0, 3.22, 0), wood, house)
	# roof ridge
	_box(Vector3(6.6, 0.12, 0.28), Vector3(0, 5.28, 0), Color(0.48, 0.16, 0.14), house)

	# door and porch
	_box(Vector3(1.15, 1.95, 0.14), Vector3(0, 1.45, 2.34), Color(0.34, 0.22, 0.13), house)
	_box(Vector3(0.95, 1.75, 0.08), Vector3(0, 1.45, 2.42), Color(0.44, 0.29, 0.18), house)
	_box(Vector3(0.85, 0.08, 0.1), Vector3(0, 1.85, 2.43), wood_light, house)
	_box(Vector3(0.85, 0.08, 0.1), Vector3(0, 1.05, 2.43), wood_light, house)
	_sphere(0.045, Vector3(0.34, 1.4, 2.48), Color(0.95, 0.82, 0.35), house, Vector3.ONE, 6, 4, 0.4)
	_box(Vector3(2.6, 0.14, 1.4), Vector3(0, 0.52, 2.95), Color(0.50, 0.36, 0.24), house)
	_box(Vector3(2.8, 0.08, 1.55), Vector3(0, 0.60, 2.95), Color(0.56, 0.41, 0.28), house)
	for px in [-1.05, 1.05]:
		_cyl(0.08, 0.1, 1.25, Vector3(px, 1.22, 3.45), wood, house, 7)
	_box(Vector3(2.8, 0.12, 0.7), Vector3(0, 1.88, 3.2), roof_dark, house)
	_box(Vector3(0.8, 0.06, 0.5), Vector3(0.75, 0.18, 3.2), stone, house)
	_box(Vector3(0.8, 0.06, 0.5), Vector3(-0.75, 0.18, 3.2), stone, house)

	# windows
	for wx in [-1.65, 1.65]:
		_build_window(Vector3(wx, 1.95, 2.33), house)
	_build_window(Vector3(-1.65, 1.95, -2.33), house, PI)
	_build_window(Vector3(1.65, 1.95, -2.33), house, PI)
	_build_window(Vector3(-2.88, 1.95, 0.0), house, PI * 0.5)

	# chimney
	_box(Vector3(0.85, 2.0, 0.85), Vector3(1.9, 4.5, -0.9), Color(0.60, 0.40, 0.34), house)
	_box(Vector3(1.0, 0.22, 1.0), Vector3(1.9, 5.5, -0.9), Color(0.50, 0.32, 0.27), house)
	for i in range(3):
		_sphere(0.12 + i * 0.03, Vector3(1.9, 5.75 + i * 0.18, -0.9), Color(0.92, 0.92, 0.94, 0.8), house, Vector3.ONE, 6, 4, 1.0)

	# planter
	_box(Vector3(0.9, 0.28, 0.32), Vector3(-1.65, 1.25, 2.45), wood, house)
	_sphere(0.08, Vector3(-1.85, 1.45, 2.5), Color(0.95, 0.35, 0.45), house, Vector3.ONE, 5, 4)
	_sphere(0.08, Vector3(-1.65, 1.47, 2.5), Color(0.98, 0.85, 0.35), house, Vector3.ONE, 5, 4)
	_sphere(0.08, Vector3(-1.45, 1.45, 2.5), Color(0.95, 0.35, 0.45), house, Vector3.ONE, 5, 4)

	var sb := StaticBody3D.new()
	sb.position = origin
	var col := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = Vector3(6.8, 3.4, 5.6)
	col.shape = shape
	col.position = Vector3(0, 1.7, 0)
	sb.add_child(col)
	sb.set_meta("display_name", "Casa")
	add_child(sb)

func _build_window(pos: Vector3, parent: Node3D, y_rot: float = 0.0) -> void:
	var w := Node3D.new()
	w.position = pos
	w.rotation.y = y_rot
	parent.add_child(w)
	_box(Vector3(1.05, 1.05, 0.1), Vector3(0, 0, 0), Color(0.44, 0.30, 0.20), w)
	_box(Vector3(0.84, 0.84, 0.06), Vector3(0, 0, 0.03), Color(0.70, 0.88, 0.98), w, Vector3.ZERO, 0.15, Color(0.7, 0.9, 1.0), 0.15)
	_box(Vector3(0.84, 0.08, 0.09), Vector3(0, 0, 0.05), Color(0.44, 0.30, 0.20), w)
	_box(Vector3(0.08, 0.84, 0.09), Vector3(0, 0, 0.05), Color(0.44, 0.30, 0.20), w)
	_box(Vector3(1.15, 0.14, 0.22), Vector3(0, -0.57, 0.07), Color(0.50, 0.34, 0.22), w)
	_box(Vector3(1.25, 0.08, 0.3), Vector3(0, -0.64, 0.1), Color(0.56, 0.40, 0.26), w)
	# shutters
	_box(Vector3(0.18, 0.95, 0.06), Vector3(-0.58, 0, 0.04), Color(0.38, 0.52, 0.32), w)
	_box(Vector3(0.18, 0.95, 0.06), Vector3(0.58, 0, 0.04), Color(0.38, 0.52, 0.32), w)

func _build_barn(origin: Vector3) -> void:
	var barn := Node3D.new()
	barn.name = "Barn"
	barn.position = origin
	add_child(barn)
	var red := Color(0.74, 0.27, 0.21)
	var red_dark := Color(0.60, 0.21, 0.17)
	var wood := Color(0.52, 0.36, 0.22)
	var white := Color(0.92, 0.90, 0.84)
	_box(Vector3(5.4, 2.6, 4.4), Vector3(0, 1.3, 0), red, barn)
	_box(Vector3(5.45, 0.35, 4.45), Vector3(0, 0.18, 0), Color(0.55, 0.48, 0.42), barn)
	_prism(Vector3(6.0, 2.0, 5.0), Vector3(0, 3.55, 0), red_dark, barn)
	_box(Vector3(6.2, 0.14, 5.2), Vector3(0, 2.55, 0), wood, barn)
	# big door
	_box(Vector3(2.0, 2.2, 0.12), Vector3(0, 1.1, 2.24), wood, barn)
	_box(Vector3(0.95, 2.05, 0.06), Vector3(-0.48, 1.1, 2.28), Color(0.58, 0.42, 0.27), barn)
	_box(Vector3(0.95, 2.05, 0.06), Vector3(0.48, 1.1, 2.28), Color(0.58, 0.42, 0.27), barn)
	_box(Vector3(0.08, 2.2, 0.16), Vector3(0, 1.1, 2.3), Color(0.40, 0.28, 0.18), barn)
	_box(Vector3(2.0, 0.08, 0.16), Vector3(0, 1.55, 2.3), Color(0.40, 0.28, 0.18), barn)
	_box(Vector3(2.0, 0.08, 0.16), Vector3(0, 0.65, 2.3), Color(0.40, 0.28, 0.18), barn)
	# X braces
	_box(Vector3(0.08, 2.1, 0.08), Vector3(-0.48, 1.1, 2.33), white, barn, Vector3(0, 0, 0.42))
	_box(Vector3(0.08, 2.1, 0.08), Vector3(-0.48, 1.1, 2.33), white, barn, Vector3(0, 0, -0.42))
	_box(Vector3(0.08, 2.1, 0.08), Vector3(0.48, 1.1, 2.33), white, barn, Vector3(0, 0, 0.42))
	_box(Vector3(0.08, 2.1, 0.08), Vector3(0.48, 1.1, 2.33), white, barn, Vector3(0, 0, -0.42))
	# loft window
	_box(Vector3(0.85, 0.85, 0.12), Vector3(0, 3.1, 2.24), wood, barn)
	_box(Vector3(0.65, 0.65, 0.06), Vector3(0, 3.1, 2.28), Color(1.0, 0.93, 0.70), barn, Vector3.ZERO, 0.2, Color(1.0,0.9,0.6), 0.4)
	# trim
	for sx in [-2.75, 2.75]:
		for sz in [-2.15, 2.15]:
			_box(Vector3(0.16, 2.7, 0.16), Vector3(sx, 1.35, sz), white, barn)
	# hay loft opening
	_box(Vector3(1.2, 0.7, 0.5), Vector3(0, 2.1, 2.0), Color(0.25, 0.18, 0.12), barn)

	var sb := StaticBody3D.new()
	sb.position = origin
	var col := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = Vector3(5.6, 3.0, 4.6)
	col.shape = shape
	col.position = Vector3(0, 1.5, 0)
	sb.add_child(col)
	sb.set_meta("display_name", "Celeiro")
	add_child(sb)

func _build_windmill(origin: Vector3) -> void:
	var wm := Node3D.new()
	wm.name = "Windmill"
	wm.position = origin
	add_child(wm)
	var wood := Color(0.72, 0.64, 0.52)
	var wood_dark := Color(0.56, 0.42, 0.28)
	_cyl(1.1, 1.7, 4.2, Vector3(0, 2.1, 0), wood, wm, 10)
	_cyl(1.15, 1.75, 0.3, Vector3(0, 0.15, 0), Color(0.56, 0.50, 0.44), wm, 10)
	_prism(Vector3(2.8, 1.2, 2.8), Vector3(0, 4.7, 0), Color(0.55, 0.23, 0.20), wm)
	_sphere(0.25, Vector3(0, 3.8, 1.35), wood_dark, wm, Vector3.ONE, 8, 6)
	for a in [0.0, PI * 0.5, PI, PI * 1.5]:
		var blade := Node3D.new()
		blade.position = Vector3(0, 3.8, 1.45)
		blade.rotation.z = a
		wm.add_child(blade)
		_box(Vector3(0.22, 2.4, 0.06), Vector3(0, 1.2, 0), wood_dark, blade)
		_box(Vector3(0.55, 1.8, 0.04), Vector3(0.2, 1.25, 0.03), Color(0.92, 0.90, 0.84), blade)

	var sb := StaticBody3D.new()
	sb.position = origin
	var col := CollisionShape3D.new()
	var shape := CylinderShape3D.new()
	shape.radius = 1.7
	shape.height = 4.5
	col.shape = shape
	col.position = Vector3(0, 2.2, 0)
	sb.add_child(col)
	sb.set_meta("display_name", "Moinho")
	add_child(sb)

func _build_fence() -> void:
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
	sb.set_meta("display_name", "Cerca")
	add_child(sb)

func _rail(a: Vector3, b: Vector3, wood: Color, wood_dark: Color, parent: Node3D) -> void:
	var mid := (a + b) * 0.5
	var len := a.distance_to(b)
	if abs(a.z - b.z) < 0.01:
		_box(Vector3(len, 0.14, 0.14), mid + Vector3(0, 0.72, 0), wood, parent)
		_box(Vector3(len, 0.14, 0.14), mid + Vector3(0, 0.42, 0), wood_dark, parent)
	else:
		_box(Vector3(0.14, 0.14, len), mid + Vector3(0, 0.72, 0), wood, parent)
		_box(Vector3(0.14, 0.14, len), mid + Vector3(0, 0.42, 0), wood_dark, parent)

func _post(pos: Vector3, parent: Node3D) -> void:
	_box(Vector3(0.22, 1.25, 0.22), pos + Vector3(0, 0.62, 0), Color(0.56, 0.40, 0.24), parent)
	_prism(Vector3(0.26, 0.2, 0.26), pos + Vector3(0, 1.34, 0), Color(0.50, 0.35, 0.21), parent)

func _build_trees() -> void:
	var positions := [
		Vector3(11.5, 0, -9), Vector3(-11, 0, 8.5), Vector3(12, 0, 9),
		Vector3(-12, 0, -8.5), Vector3(4.5, 0, -10.5), Vector3(-5, 0, 10),
		Vector3(13.5, 0, 0), Vector3(-13.5, 0, 3)
	]
	var i := 0
	for p in positions:
		_tree(p, 0.92 + float(i % 4) * 0.1, i % 2 == 0)
		i += 1

func _tree(pos: Vector3, s: float = 1.0, tall: bool = false) -> void:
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
	sb.set_meta("display_name", "Árvore")
	sb.add_child(col)

func _build_props() -> void:
	_build_well(Vector3(3.0, 0, -5.2))
	_build_hay(Vector3(-3.8, 0, -6.5))
	_build_hay(Vector3(-2.9, 0, -7.1))
	_build_crate(Vector3(-3.4, 0, -1.9), 0.95)
	_build_crate(Vector3(-2.5, 0, -1.25), 0.7)
	_build_crate(Vector3(-2.95, 0, -1.0), 0.5)
	_build_barrel(Vector3(-4.1, 0, -0.9))
	_build_barrel(Vector3(-4.7, 0, -1.4))
	_build_lamp(Vector3(-0.2, 0, -2.2))
	_build_lamp(Vector3(-4.8, 0, 4.2))
	_build_cart(Vector3(9.5, 0, 1.5))
	_build_scarecrow(Vector3(4.8, 0, 6.2))

func _build_well(origin: Vector3) -> void:
	var well := Node3D.new()
	well.name = "Well"
	well.position = origin
	add_child(well)
	var stone := Color(0.58, 0.58, 0.60)
	var stone_dark := Color(0.48, 0.48, 0.52)
	var wood := Color(0.50, 0.35, 0.22)
	_cyl(1.1, 1.22, 0.9, Vector3(0, 0.45, 0), stone, well, 12)
	for i in range(8):
		var a := i * TAU / 8.0
		_box(Vector3(0.35, 0.18, 0.12), Vector3(cos(a) * 1.1, 0.25 + (i % 2) * 0.22, sin(a) * 1.1), stone_dark, well, Vector3(0, -a, 0))
	_cyl(1.05, 1.05, 0.14, Vector3(0, 0.93, 0), stone_dark, well, 12)
	_cyl(0.82, 0.82, 0.2, Vector3(0, 0.92, 0), Color(0.18, 0.40, 0.70), well, 12)
	_box(Vector3(0.18, 1.85, 0.18), Vector3(-0.88, 1.65, 0), wood, well)
	_box(Vector3(0.18, 1.85, 0.18), Vector3(0.88, 1.65, 0), wood, well)
	_prism(Vector3(2.3, 0.8, 1.35), Vector3(0, 2.75, 0), Color(0.60, 0.24, 0.20), well)
	_cyl(0.07, 0.07, 0.9, Vector3(0, 1.95, 0), wood, well, 7, Vector3(0, 0, PI / 2))
	_box(Vector3(0.22, 0.22, 0.22), Vector3(0, 1.2, 0), Color(0.42, 0.30, 0.20), well)
	_cyl(0.025, 0.025, 0.8, Vector3(0, 1.45, 0), Color(0.35, 0.30, 0.28), well, 5)

	var sb := StaticBody3D.new()
	sb.position = origin
	var col := CollisionShape3D.new()
	var shape := CylinderShape3D.new()
	shape.radius = 1.25
	shape.height = 1.1
	col.shape = shape
	col.position = Vector3(0, 0.55, 0)
	sb.add_child(col)
	sb.set_meta("display_name", "Poço")
	add_child(sb)

func _build_hay(origin: Vector3) -> void:
	var h := Node3D.new()
	h.position = origin
	add_child(h)
	_cyl(0.58, 0.58, 0.95, Vector3(0, 0.58, 0), Color(0.88, 0.76, 0.34), h, 10, Vector3(0, 0, PI / 2))
	_cyl(0.62, 0.62, 0.1, Vector3(-0.38, 0.58, 0), Color(0.74, 0.62, 0.28), h, 10, Vector3(0, 0, PI / 2))
	_cyl(0.62, 0.62, 0.1, Vector3(0.38, 0.58, 0), Color(0.74, 0.62, 0.28), h, 10, Vector3(0, 0, PI / 2))
	_box(Vector3(0.9, 0.04, 0.06), Vector3(0, 0.58, 0.56), Color(0.66, 0.54, 0.24), h)

	# colisão do feno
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

func _build_crate(origin: Vector3, s: float = 1.0) -> void:
	var c := Node3D.new()
	c.position = origin
	c.scale = Vector3.ONE * s
	add_child(c)
	var wood := Color(0.64, 0.46, 0.28)
	var dark := Color(0.50, 0.35, 0.20)
	_box(Vector3(0.92, 0.92, 0.92), Vector3(0, 0.46, 0), wood, c)
	for y in [0.02, 0.46, 0.90]:
		_box(Vector3(0.98, 0.07, 0.98), Vector3(0, y, 0), dark, c)
	for sx in [-0.45, 0.45]:
		for sz in [-0.45, 0.45]:
			_box(Vector3(0.08, 0.96, 0.08), Vector3(sx, 0.46, sz), dark, c)
	_box(Vector3(0.08, 1.0, 0.08), Vector3(0, 0.46, 0.46), dark, c, Vector3(0.7, 0, 0))
	_box(Vector3(0.08, 1.0, 0.08), Vector3(0, 0.46, -0.46), dark, c, Vector3(-0.7, 0, 0))

	# colisão da caixa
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

func _build_barrel(origin: Vector3) -> void:
	var b := Node3D.new()
	b.position = origin
	add_child(b)
	var wood := Color(0.58, 0.40, 0.24)
	var metal := Color(0.36, 0.28, 0.20)
	_cyl(0.44, 0.52, 1.0, Vector3(0, 0.5, 0), wood, b, 12)
	_cyl(0.54, 0.54, 0.08, Vector3(0, 0.76, 0), metal, b, 12)
	_cyl(0.54, 0.54, 0.08, Vector3(0, 0.24, 0), metal, b, 12)
	_cyl(0.46, 0.46, 0.04, Vector3(0, 1.0, 0), Color(0.50, 0.35, 0.22), b, 12)

	# colisão do barril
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

func _build_lamp(origin: Vector3) -> void:
	var l := Node3D.new()
	l.position = origin
	add_child(l)
	var metal := Color(0.28, 0.25, 0.24)
	_cyl(0.07, 0.1, 2.0, Vector3(0, 1.0, 0), metal, l, 7)
	_box(Vector3(0.14, 0.14, 0.14), Vector3(0, 0.07, 0), metal, l)
	_box(Vector3(0.35, 0.06, 0.35), Vector3(0, 2.02, 0), metal, l)
	_cyl(0.16, 0.22, 0.28, Vector3(0, 1.82, 0), metal, l, 6)
	_sphere(0.14, Vector3(0, 1.8, 0), Color(1.0, 0.93, 0.72), l, Vector3(1, 1.2, 1), 8, 6, 0.2, Color(1.0, 0.9, 0.6), 1.4)
	var light := OmniLight3D.new()
	light.position = Vector3(0, 1.8, 0)
	light.light_color = Color(1.0, 0.9, 0.72)
	light.light_energy = 1.0
	light.omni_range = 5.0
	light.shadow_enabled = true
	l.add_child(light)

	# colisão da lâmpada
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

func _build_cart(origin: Vector3) -> void:
	var cart := Node3D.new()
	cart.position = origin
	cart.rotation.y = -0.35
	add_child(cart)
	var wood := Color(0.58, 0.41, 0.25)
	var dark := Color(0.44, 0.30, 0.18)
	_box(Vector3(1.8, 0.12, 1.1), Vector3(0, 0.65, 0), wood, cart)
	_box(Vector3(1.8, 0.5, 0.08), Vector3(0, 0.9, -0.5), wood, cart)
	_box(Vector3(1.8, 0.5, 0.08), Vector3(0, 0.9, 0.5), wood, cart)
	_box(Vector3(0.08, 0.5, 1.0), Vector3(-0.86, 0.9, 0), wood, cart)
	_box(Vector3(0.08, 0.35, 1.0), Vector3(0.86, 0.82, 0), wood, cart)
	for wx in [-0.55, 0.55]:
		_cyl(0.38, 0.38, 0.1, Vector3(wx, 0.38, 0.62), dark, cart, 10, Vector3(PI * 0.5, 0, 0))
		_cyl(0.38, 0.38, 0.1, Vector3(wx, 0.38, -0.62), dark, cart, 10, Vector3(PI * 0.5, 0, 0))
		_cyl(0.08, 0.08, 1.3, Vector3(wx, 0.38, 0), dark, cart, 6, Vector3(PI * 0.5, 0, 0))
	_box(Vector3(1.2, 0.1, 0.12), Vector3(-1.35, 0.55, 0.25), wood, cart)
	_box(Vector3(1.2, 0.1, 0.12), Vector3(-1.35, 0.55, -0.25), wood, cart)

	# colisão da carroça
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

func _build_scarecrow(origin: Vector3) -> void:
	var sc := Node3D.new()
	sc.position = origin
	add_child(sc)
	var wood := Color(0.52, 0.38, 0.24)
	var cloth := Color(0.74, 0.45, 0.22)
	_cyl(0.05, 0.06, 1.8, Vector3(0, 0.9, 0), wood, sc, 6)
	_cyl(0.05, 0.05, 1.2, Vector3(0, 1.35, 0), wood, sc, 6, Vector3(0, 0, PI * 0.5))
	_sphere(0.18, Vector3(0, 1.75, 0), Color(0.92, 0.82, 0.62), sc, Vector3(1,1.1,1), 8, 6)
	_cyl(0.26, 0.26, 0.04, Vector3(0, 1.86, 0), Color(0.58, 0.42, 0.24), sc, 8)
	_cyl(0.15, 0.17, 0.16, Vector3(0, 1.94, 0), Color(0.52, 0.38, 0.22), sc, 8)
	_box(Vector3(0.45, 0.5, 0.2), Vector3(0, 1.25, 0), cloth, sc)
	_box(Vector3(0.12, 0.45, 0.12), Vector3(-0.42, 1.15, 0), cloth, sc, Vector3(0,0,0.2))
	_box(Vector3(0.12, 0.45, 0.12), Vector3(0.42, 1.15, 0), cloth, sc, Vector3(0,0,-0.2))

	# colisão do espantalho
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

func _build_rocks() -> void:
	var rocks := [
		[Vector3(-8.5, 0.16, 3.0), Vector3(0.75, 0.38, 0.58), Color(0.55, 0.56, 0.58)],
		[Vector3(-7.9, 0.11, 3.6), Vector3(0.48, 0.24, 0.42), Color(0.62, 0.62, 0.64)],
		[Vector3(-8.8, 0.09, 3.7), Vector3(0.35, 0.18, 0.32), Color(0.50, 0.51, 0.54)],
		[Vector3(10.2, 0.13, 1.5), Vector3(0.55, 0.30, 0.48), Color(0.58, 0.58, 0.60)],
		[Vector3(1.8, 0.11, 9.2), Vector3(0.42, 0.22, 0.38), Color(0.60, 0.60, 0.62)],
		[Vector3(-12.5, 0.1, -4.5), Vector3(0.5, 0.24, 0.4), Color(0.57, 0.57, 0.59)],
	]
	for r in rocks:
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
		add_child(sb)

func _build_flowers() -> void:
	var colors := [Color(1.0, 0.45, 0.55), Color(1.0, 0.85, 0.35), Color(0.85, 0.55, 1.0), Color(1.0, 1.0, 1.0), Color(1.0, 0.55, 0.25)]
	var positions := [
		Vector3(-4.8,0,1.8), Vector3(-5.4,0,2.3), Vector3(-4.2,0,2.4),
		Vector3(1.2,0,-7.8), Vector3(1.8,0,-7.2), Vector3(0.8,0,-7.0),
		Vector3(-9.0,0,-2.2), Vector3(9.0,0,-2.8), Vector3(11.5,0,5.5), Vector3(-11.0,0,-1.5)
	]
	var idx := 0
	for p in positions:
		var c: Color = colors[idx % colors.size()]
		var h := 0.18 + float(idx % 3) * 0.04
		_cyl(0.012, 0.016, h, p + Vector3(0, h * 0.5, 0), Color(0.26, 0.52, 0.22), self, 4)
		for petal in range(5):
			var a := petal * TAU / 5.0
			_sphere(0.03, p + Vector3(cos(a) * 0.035, h + 0.02, sin(a) * 0.035), c, self, Vector3(1,0.7,1), 5, 4)
		_sphere(0.02, p + Vector3(0, h + 0.02, 0), Color(1.0, 0.92, 0.45), self, Vector3.ONE, 4, 3)
		idx += 1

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
