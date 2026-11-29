@tool
extends Node3D

signal harvested

enum PlotState { EMPTY, GROWING, READY }

@export var kind: int = 0
@export var grow_time: float = 20.0

var state: PlotState = PlotState.EMPTY
var grow_timer: float = 0.0
var player_near: bool = false

var _base: Node3D
var _crop: Node3D
var _area: Area3D

func _ready() -> void:
	_rebuild_visuals()
	_ensure_area()

func setup(plot_kind: int) -> void:
	kind = plot_kind
	state = PlotState.EMPTY
	grow_timer = 0.0
	player_near = false
	_rebuild_visuals()
	_ensure_area()

func _process(delta: float) -> void:
	if Engine.is_editor_hint():
		return
	if state == PlotState.GROWING:
		grow_timer -= delta
		if grow_timer <= 0.0:
			state = PlotState.READY
			_rebuild_visuals()

func can_interact() -> bool:
	return state == PlotState.EMPTY or state == PlotState.READY

func is_player_near() -> bool:
	return player_near

func get_prompt() -> String:
	match state:
		PlotState.EMPTY:
			return "E: Plantar"
		PlotState.GROWING:
			return "Crescendo..."
		PlotState.READY:
			return "E: Colher"
	return ""

func interact(_player: Node = null) -> void:
	if Engine.is_editor_hint():
		return
	if state == PlotState.EMPTY:
		state = PlotState.GROWING
		grow_timer = grow_time
		_rebuild_visuals()
	elif state == PlotState.READY:
		state = PlotState.EMPTY
		grow_timer = 0.0
		_rebuild_visuals()
		harvested.emit()

func _ensure_area() -> void:
	if _area and is_instance_valid(_area):
		return
	_area = Area3D.new()
	_area.name = "InteractArea"
	var col := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = Vector3(1.8, 1.2, 1.8)
	col.shape = shape
	col.position = Vector3(0, 0.6, 0)
	_area.add_child(col)
	_area.body_entered.connect(_on_body_entered)
	_area.body_exited.connect(_on_body_exited)
	add_child(_area)

func _on_body_entered(body: Node) -> void:
	if body.is_in_group("player") or body.name == "Player":
		player_near = true

func _on_body_exited(body: Node) -> void:
	if body.is_in_group("player") or body.name == "Player":
		player_near = false

func _clear_children_for_rebuild() -> void:
	for c in get_children():
		c.free()
	_area = null
	_base = null
	_crop = null

func _rebuild_visuals() -> void:
	_clear_children_for_rebuild()
	_ensure_area()
	_base = Node3D.new()
	_base.name = "Base"
	add_child(_base)
	_crop = Node3D.new()
	_crop.name = "Crop"
	add_child(_crop)
	_build_base(_base)
	_build_crop(_crop)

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

func _box(size: Vector3, pos: Vector3, color: Color, parent: Node3D, rot := Vector3.ZERO, roughness: float = 0.88) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	mi.mesh = mesh
	mi.position = pos
	mi.rotation = rot
	mi.material_override = _mat(color, roughness)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	parent.add_child(mi)
	return mi

func _cyl(top_r: float, bot_r: float, h: float, pos: Vector3, color: Color, parent: Node3D, segments: int = 8, rot := Vector3.ZERO) -> MeshInstance3D:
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
	mi.material_override = _mat(color)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	parent.add_child(mi)
	return mi

func _sphere(radius: float, pos: Vector3, color: Color, parent: Node3D, scale := Vector3.ONE, segments: int = 8, rings: int = 6) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var mesh := SphereMesh.new()
	mesh.radius = radius
	mesh.height = radius * 2.0
	mesh.radial_segments = segments
	mesh.rings = rings
	mi.mesh = mesh
	mi.position = pos
	mi.scale = scale
	mi.material_override = _mat(color)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	parent.add_child(mi)
	return mi

func _build_base(parent: Node3D) -> void:
	_box(Vector3(1.55, 0.14, 1.65), Vector3(0, 0, 0), Color(0.33, 0.23, 0.15), parent)
	_box(Vector3(1.45, 0.05, 1.55), Vector3(0, 0.08, 0), Color(0.42, 0.30, 0.20), parent)
	for r in range(4):
		var rz := (r - 1.5) * 0.36
		_box(Vector3(1.32, 0.07, 0.16), Vector3(0, 0.1, rz), Color(0.37, 0.27, 0.18), parent)
	for sx in [-0.72, 0.72]:
		for sz in [-0.78, 0.78]:
			_box(Vector3(0.08, 0.18, 0.08), Vector3(sx, 0.08, sz), Color(0.50, 0.36, 0.23), parent)

func get_crop_name() -> String:
	match kind:
		0:
			return "Milho"
		1:
			return "Feijão"
		2:
			return "Alface"
		3:
			return "Tomate"
	return "Cultivo"

func _build_crop(parent: Node3D) -> void:
	if state == PlotState.EMPTY:
		return
	var scale_factor := 0.55 if state == PlotState.GROWING else 1.0
	match kind:
		0:
			_crop_corn(parent, scale_factor)
		1:
			_crop_beans(parent, scale_factor)
		2:
			_crop_lettuce(parent, scale_factor)
		3:
			_crop_tomato(parent, scale_factor)
		_:
			_crop_lettuce(parent, scale_factor)

func _crop_corn(parent: Node3D, s: float) -> void:
	for i in range(2):
		for j in range(2):
			var p := Vector3((i - 0.5) * 0.58, 0.1, (j - 0.5) * 0.58)
			_cyl(0.02 * s, 0.035 * s, 0.72 * s, p + Vector3(0, 0.36 * s, 0), Color(0.45, 0.68, 0.24), parent, 6)
			_box(Vector3(0.09, 0.28, 0.02) * s, p + Vector3(0.06, 0.28, 0) * s, Color(0.38, 0.62, 0.28), parent, Vector3(0, 0, 0.45))
			_box(Vector3(0.09, 0.28, 0.02) * s, p + Vector3(-0.06, 0.40, 0) * s, Color(0.38, 0.62, 0.28), parent, Vector3(0, 0, -0.45))
			_box(Vector3(0.08, 0.24, 0.02) * s, p + Vector3(0.05, 0.50, 0.02) * s, Color(0.42, 0.66, 0.30), parent, Vector3(0.2, 0, 0.35))
			_sphere(0.055 * s, p + Vector3(0.03, 0.52 * s, 0.0), Color(0.93, 0.84, 0.30), parent, Vector3(0.75, 1.5, 0.75), 6, 5)
			if s > 0.8:
				_sphere(0.03 * s, p + Vector3(0, 0.74 * s, 0), Color(0.78, 0.60, 0.28), parent, Vector3(0.8, 1.4, 0.8), 5, 4)

func _crop_beans(parent: Node3D, s: float) -> void:
	for i in range(4):
		for j in range(2):
			var p := Vector3((i - 1.5) * 0.34, 0.1, (j - 0.5) * 0.52)
			_cyl(0.012 * s, 0.02 * s, 0.34 * s, p + Vector3(0, 0.17 * s, 0), Color(0.34, 0.58, 0.28), parent, 5)
			_sphere(0.055 * s, p + Vector3(0.03, 0.22 * s, 0), Color(0.30, 0.68, 0.34), parent, Vector3(1.1, 0.7, 1.0), 6, 4)
			_sphere(0.05 * s, p + Vector3(-0.03, 0.30 * s, 0.02), Color(0.36, 0.74, 0.38), parent, Vector3(1.0, 0.7, 1.0), 6, 4)
			if s > 0.8:
				_sphere(0.028 * s, p + Vector3(0.05, 0.27 * s, -0.02), Color(0.46, 0.72, 0.30), parent, Vector3(0.7, 1.4, 0.7), 5, 4)
				_sphere(0.028 * s, p + Vector3(-0.05, 0.18 * s, 0.03), Color(0.46, 0.72, 0.30), parent, Vector3(0.7, 1.4, 0.7), 5, 4)

func _crop_lettuce(parent: Node3D, s: float) -> void:
	for i in range(3):
		for j in range(2):
			var p := Vector3((i - 1) * 0.42, 0.16, (j - 0.5) * 0.52)
			_sphere(0.12 * s, p + Vector3(0, 0.07 * s, 0), Color(0.34, 0.70, 0.34), parent, Vector3(1.2, 0.65, 1.2), 7, 5)
			_sphere(0.095 * s, p + Vector3(0.04, 0.10 * s, 0.03), Color(0.46, 0.82, 0.42), parent, Vector3(1.1, 0.7, 1.1), 6, 4)
			_sphere(0.085 * s, p + Vector3(-0.04, 0.11 * s, -0.03), Color(0.54, 0.88, 0.48), parent, Vector3(1.0, 0.7, 1.0), 6, 4)
			_sphere(0.06 * s, p + Vector3(0, 0.13 * s, 0), Color(0.70, 0.92, 0.58), parent, Vector3(0.9, 0.65, 0.9), 5, 4)

func _crop_tomato(parent: Node3D, s: float) -> void:
	for i in range(3):
		for j in range(2):
			var p := Vector3((i - 1) * 0.42, 0.12, (j - 0.5) * 0.52)
			_cyl(0.015 * s, 0.025 * s, 0.34 * s, p + Vector3(0, 0.17 * s, 0), Color(0.30, 0.52, 0.24), parent, 5)
			_sphere(0.07 * s, p + Vector3(0.04, 0.28 * s, 0.0), Color(0.34, 0.70, 0.32), parent, Vector3(1.2, 0.7, 1.0), 6, 4)
			_sphere(0.07 * s, p + Vector3(-0.04, 0.22 * s, 0.02), Color(0.30, 0.64, 0.30), parent, Vector3(1.2, 0.7, 1.0), 6, 4)
			if s > 0.8:
				var fruit_col := Color(0.92, 0.28, 0.22)
				_sphere(0.045 * s, p + Vector3(0.05, 0.20 * s, 0.04), fruit_col, parent, Vector3.ONE, 6, 4)
				_sphere(0.045 * s, p + Vector3(-0.03, 0.30 * s, -0.03), fruit_col, parent, Vector3.ONE, 6, 4)
				_sphere(0.038 * s, p + Vector3(0.0, 0.25 * s, -0.05), Color(0.95, 0.35, 0.25), parent, Vector3.ONE, 6, 4)
