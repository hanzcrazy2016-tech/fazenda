import sys
path=r"D:\Opencode\Games\Fazenda\scripts\world.gd"
text=open(path,encoding='utf-8').read()

old_header='''@tool
extends Node3D

@export var world_size: float = 48.0

func _ready() -> void:
	_rebuild()'''
new_header='''@tool
extends Node3D

@export var world_size: float = 48.0
@export var harvest_goal: int = 3

var harvest_count: int = 0
var plots: Array = []

signal harvest_count_changed(count: int, goal: int)

func _ready() -> void:
	_rebuild()'''
if old_header not in text: print('header missing'); sys.exit(1)
text=text.replace(old_header,new_header)

old_rebuild='''func _rebuild() -> void:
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
	_build_flowers()'''
new_rebuild='''func _rebuild() -> void:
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
	if not Engine.is_editor_hint():
		harvest_count_changed.emit(harvest_count, harvest_goal)'''
if old_rebuild not in text: print('rebuild missing'); sys.exit(1)
text=text.replace(old_rebuild,new_rebuild)

old_plots='''func _build_farm_plots() -> void:
	var base := Vector3(2.6, 0.1, -0.6)
	for row in range(3):
		for col in range(4):
			var pos := base + Vector3(col * 1.75, 0, row * 1.85)
			_plot(pos, (row + col) % 3)

func _plot(pos: Vector3, kind: int) -> void:
	_box(Vector3(1.55, 0.14, 1.65), pos, Color(0.33, 0.23, 0.15))
	_box(Vector3(1.45, 0.05, 1.55), pos + Vector3(0, 0.08, 0), Color(0.42, 0.30, 0.20))
	for r in range(4):
		var rz := pos.z + (r - 1.5) * 0.36
		_box(Vector3(1.32, 0.07, 0.16), Vector3(pos.x, pos.y + 0.1, rz), Color(0.37, 0.27, 0.18))
	# wooden border posts
	for sx in [-0.72, 0.72]:
		for sz in [-0.78, 0.78]:
			_box(Vector3(0.08, 0.18, 0.08), pos + Vector3(sx, 0.08, sz), Color(0.50, 0.36, 0.23))
	if kind == 0:
		_crop_leafy(pos)
	elif kind == 1:
		_crop_tall(pos)
	else:
		_crop_sprouts(pos)

func _crop_sprouts(pos: Vector3) -> void:
	for i in range(4):
		for j in range(3):
			var p := pos + Vector3((i - 1.5) * 0.32, 0.15, (j - 1.0) * 0.38)
			_cyl(0.0, 0.045, 0.12, p, Color(0.30, 0.68, 0.32), self, 5)
			_sphere(0.045, p + Vector3(0, 0.07, 0), Color(0.46, 0.84, 0.44), self, Vector3.ONE, 5, 4)

func _crop_leafy(pos: Vector3) -> void:
	for i in range(3):
		for j in range(2):
			var p := pos + Vector3((i - 1) * 0.42, 0.16, (j - 0.5) * 0.52)
			_cyl(0.018, 0.035, 0.1, p, Color(0.28, 0.52, 0.25), self, 5)
			_sphere(0.11, p + Vector3(0, 0.09, 0), Color(0.22, 0.60, 0.27), self, Vector3(1.15, 0.65, 1.15), 7, 5)
			_sphere(0.08, p + Vector3(0.05, 0.12, 0.03), Color(0.32, 0.72, 0.34), self, Vector3(1, 0.7, 1), 6, 4)
			_sphere(0.06, p + Vector3(-0.04, 0.11, -0.04), Color(0.28, 0.66, 0.30), self, Vector3(1, 0.7, 1), 5, 4)

func _crop_tall(pos: Vector3) -> void:
	for i in range(2):
		for j in range(2):
			var p := pos + Vector3((i - 0.5) * 0.58, 0.1, (j - 0.5) * 0.58)
			_cyl(0.018, 0.03, 0.55, p + Vector3(0, 0.27, 0), Color(0.50, 0.70, 0.28), self, 5)
			_box(Vector3(0.08, 0.22, 0.02), p + Vector3(0.05, 0.28, 0), Color(0.40, 0.66, 0.30), self, Vector3(0, 0, 0.4))
			_box(Vector3(0.08, 0.22, 0.02), p + Vector3(-0.05, 0.38, 0), Color(0.40, 0.66, 0.30), self, Vector3(0, 0, -0.4))
			_sphere(0.065, p + Vector3(0, 0.58, 0), Color(0.88, 0.80, 0.30), self, Vector3(0.75, 1.3, 0.75), 6, 5)'''
new_plots='''func _build_farm_plots() -> void:
	var base := Vector3(2.6, 0.1, -0.6)
	for row in range(3):
		for col in range(4):
			var pos := base + Vector3(col * 1.75, 0, row * 1.85)
			_spawn_plot(pos, (row + col) % 3)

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
	return nearest'''
if old_plots not in text: print('plots missing'); sys.exit(1)
text=text.replace(old_plots,new_plots)

open(path,'w',encoding='utf-8',newline='\n').write(text)
print('ok')
