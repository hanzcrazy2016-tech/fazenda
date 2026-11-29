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

func set_kind(new_kind: int) -> void:
	if new_kind < 0 or new_kind > 3 or new_kind == kind:
		return
	kind = new_kind
	_rebuild_visuals()

func can_interact() -> bool:
	return state == PlotState.EMPTY or state == PlotState.READY

func is_player_near() -> bool:
	return player_near

func get_prompt() -> String:
	match state:
		PlotState.EMPTY:
			return "F: Plantar"
		PlotState.GROWING:
			return "Crescendo..."
		PlotState.READY:
			return "F: Colher"
	return ""

func interact(_player: Node = null) -> String:
	if Engine.is_editor_hint():
		return ""
	if state == PlotState.EMPTY:
		state = PlotState.GROWING
		grow_timer = grow_time
		_rebuild_visuals()
		return "Plant"
	elif state == PlotState.READY:
		state = PlotState.EMPTY
		grow_timer = 0.0
		_rebuild_visuals()
		harvested.emit()
		return "Harvest"
	return ""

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

func get_display_name() -> String:
	return get_crop_name()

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
	# Milho realistico: caule alto (~75% do personagem), 2 folhas longas apontando para cima junto ao caule, espiga amarela no topo.
	for i in range(2):
		for j in range(2):
			var p := Vector3((i - 0.5) * 0.56, 0.12, (j - 0.5) * 0.56)
			var h := 1.15 * s
			# caule
			_cyl(0.016 * s, 0.028 * s, h, p + Vector3(0, h * 0.5, 0), Color(0.38, 0.58, 0.20), parent, 6)
			# duas folhas longas, rente ao caule, inclinadas para cima
			var leaf_len := 0.62 * s
			_box(Vector3(0.045 * s, leaf_len, 0.012 * s), p + Vector3(0.055 * s, h * 0.46, 0.0), Color(0.30, 0.62, 0.24), parent, Vector3(0.0, 0.0, -0.30))
			_box(Vector3(0.045 * s, leaf_len, 0.012 * s), p + Vector3(-0.055 * s, h * 0.60, 0.0), Color(0.27, 0.58, 0.22), parent, Vector3(0.0, 0.0, 0.30))
			# nervura central clara das folhas
			_box(Vector3(0.010 * s, leaf_len * 0.85, 0.008 * s), p + Vector3(0.052 * s, h * 0.47, 0.008 * s), Color(0.42, 0.72, 0.34), parent, Vector3(0.0, 0.0, -0.30))
			_box(Vector3(0.010 * s, leaf_len * 0.85, 0.008 * s), p + Vector3(-0.052 * s, h * 0.61, 0.008 * s), Color(0.38, 0.68, 0.30), parent, Vector3(0.0, 0.0, 0.30))
			# espiga: aparece so no ultimo estagio (pronta para colher)
			if s > 0.8:
				var cob_pos := p + Vector3(0.04 * s, h * 0.78, 0.0)
				var cob_r := 0.075 * s
				_sphere(cob_r, cob_pos, Color(0.97, 0.86, 0.22), parent, Vector3(0.85, 2.2, 0.85), 8, 6)
				# palhas enroladas em volta da espiga, deixando so uma parte amarela a mostra
				for k in range(5):
					var a := k * TAU / 5.0
					var husk_pos := cob_pos + Vector3(cos(a) * 0.062 * s, -0.055 * s, sin(a) * 0.062 * s)
					var husk_rot := Vector3(0.10 + float(k % 2) * 0.05, PI * 0.5 - a, 0.0)
					var husk_col := Color(0.36, 0.62, 0.24) if k % 2 == 0 else Color(0.42, 0.68, 0.28)
					_box(Vector3(0.078 * s, 0.30 * s, 0.012 * s), husk_pos, husk_col, parent, husk_rot)
					_box(Vector3(0.012 * s, 0.26 * s, 0.010 * s), husk_pos + Vector3(cos(a) * 0.008 * s, 0.01 * s, sin(a) * 0.008 * s), Color(0.50, 0.74, 0.32), parent, husk_rot)
				# cabelo do milho no topo
				_cyl(0.004 * s, 0.004 * s, 0.10 * s, cob_pos + Vector3(0.0, cob_r * 2.2, 0.0), Color(0.72, 0.56, 0.30), parent, 4, Vector3(0.2, 0, 0.2))

func _crop_beans(parent: Node3D, s: float) -> void:
	# Feijao: haste, folhas e vagens com graos aparentes (o feijao fica dentro das vagens).
	for i in range(4):
		for j in range(2):
			var p := Vector3((i - 1.5) * 0.34, 0.12, (j - 0.5) * 0.52)
			var stem_h := 0.46 * s
			_cyl(0.008 * s, 0.012 * s, stem_h, p + Vector3(0, stem_h * 0.5, 0), Color(0.32, 0.52, 0.24), parent, 5)
			# folhas
			_sphere(0.045 * s, p + Vector3(0.03, stem_h * 0.55, 0.0), Color(0.28, 0.62, 0.30), parent, Vector3(1.3, 0.55, 0.9), 6, 4)
			_sphere(0.042 * s, p + Vector3(-0.03, stem_h * 0.75, 0.02), Color(0.34, 0.70, 0.34), parent, Vector3(1.2, 0.55, 0.9), 6, 4)
			_sphere(0.038 * s, p + Vector3(0.0, stem_h * 0.95, -0.01), Color(0.30, 0.66, 0.32), parent, Vector3(1.1, 0.55, 0.9), 6, 4)
			# vagens aparecem so no ultimo estagio (prontas para colher)
			if s > 0.8:
				var pod_col := Color(0.44, 0.70, 0.26)
				var pod_light := Color(0.56, 0.78, 0.32)
				var pods := [
					[Vector3(0.060, stem_h * 0.60, 0.03), 0.30],
					[Vector3(-0.060, stem_h * 0.42, -0.02), 0.27],
					[Vector3(0.025, stem_h * 0.28, -0.045), 0.24],
				]
				for pod in pods:
					var center: Vector3 = p + pod[0]
					var plen: float = pod[1] * s
					_sphere(0.032 * s, center, pod_col, parent, Vector3(0.60, 2.1, 0.60), 7, 5)
					_sphere(0.020 * s, center + Vector3(0.008 * s, plen * 0.08, 0.008 * s), pod_light, parent, Vector3(0.5, 2.0, 0.5), 6, 5)
					_sphere(0.013 * s, center + Vector3(0, -plen * 0.55, 0), Color(0.38, 0.62, 0.24), parent, Vector3(0.6, 1.2, 0.6), 5, 4)

func _crop_lettuce(parent: Node3D, s: float) -> void:
	# Alface: roseta em camadas, mais volumosa e natural.
	for i in range(3):
		for j in range(2):
			var p := Vector3((i - 1) * 0.42, 0.12, (j - 0.5) * 0.52)
			var base_col := Color(0.30, 0.62, 0.30)
			var mid_col := Color(0.42, 0.76, 0.38)
			var light_col := Color(0.62, 0.88, 0.50)
			# folhas externas
			for k in range(6):
				var a := k * TAU / 6.0
				var r := 0.085 * s
				_sphere(0.055 * s, p + Vector3(cos(a) * r, 0.05 * s, sin(a) * r), base_col, parent, Vector3(1.25, 0.45, 0.95), 6, 4)
			# miolo
			_sphere(0.075 * s, p + Vector3(0, 0.075 * s, 0), mid_col, parent, Vector3(1.15, 0.7, 1.15), 7, 5)
			_sphere(0.055 * s, p + Vector3(0.015 * s, 0.10 * s, 0.0), light_col, parent, Vector3(1.0, 0.75, 1.0), 6, 4)
			_sphere(0.038 * s, p + Vector3(-0.01 * s, 0.12 * s, 0.01 * s), Color(0.72, 0.93, 0.60), parent, Vector3(0.95, 0.7, 0.95), 5, 4)

func _crop_tomato(parent: Node3D, s: float) -> void:
	# Tomate: caule, folhas e frutos vermelhos, com apoio simples.
	for i in range(3):
		for j in range(2):
			var p := Vector3((i - 1) * 0.42, 0.12, (j - 0.5) * 0.52)
			var stem_h := 0.58 * s
			# estaca
			_cyl(0.008 * s, 0.01 * s, 0.62 * s, p + Vector3(0.03 * s, 0.31 * s, 0), Color(0.46, 0.34, 0.22), parent, 5)
			# caule
			_cyl(0.012 * s, 0.018 * s, stem_h, p + Vector3(0, stem_h * 0.5, 0), Color(0.28, 0.50, 0.24), parent, 5)
			# folhas
			_sphere(0.055 * s, p + Vector3(0.05, stem_h * 0.45, 0.0), Color(0.30, 0.62, 0.30), parent, Vector3(1.3, 0.55, 1.0), 6, 4)
			_sphere(0.05 * s, p + Vector3(-0.05, stem_h * 0.65, 0.02), Color(0.34, 0.68, 0.32), parent, Vector3(1.3, 0.55, 1.0), 6, 4)
			_sphere(0.045 * s, p + Vector3(0.02, stem_h * 0.85, -0.02), Color(0.28, 0.58, 0.28), parent, Vector3(1.2, 0.55, 1.0), 6, 4)
			if s > 0.8:
				var fruit := Color(0.90, 0.22, 0.18)
				var fruit2 := Color(0.96, 0.34, 0.24)
				_sphere(0.042 * s, p + Vector3(0.055, stem_h * 0.52, 0.03), fruit, parent, Vector3.ONE, 7, 5)
				_sphere(0.042 * s, p + Vector3(-0.045, stem_h * 0.72, -0.02), fruit2, parent, Vector3.ONE, 7, 5)
				_sphere(0.038 * s, p + Vector3(0.02, stem_h * 0.35, -0.045), fruit, parent, Vector3.ONE, 7, 5)
				# cálice verde
				_sphere(0.012 * s, p + Vector3(0.055, stem_h * 0.555, 0.03), Color(0.34, 0.62, 0.28), parent, Vector3(1.4, 0.5, 1.4), 5, 4)
				_sphere(0.012 * s, p + Vector3(-0.045, stem_h * 0.755, -0.02), Color(0.34, 0.62, 0.28), parent, Vector3(1.4, 0.5, 1.4), 5, 4)
