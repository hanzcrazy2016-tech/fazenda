extends CanvasLayer

const INVENTORY_SCRIPT := preload("res://scripts/inventory.gd")

@onready var objective_label: Label = $HUD/ObjectiveLabel
@onready var stamina_bar: ProgressBar = $HUD/StaminaBar
@onready var prompt_label: Label = $PromptLabel
@onready var target_label: Label = $TargetLabel

var _player: Node
var _world: Node
var _inv_panel: Control
var _selected_label: Label
var _slot_panels: Array[PanelContainer] = []
var _slot_icons: Array[Panel] = []
var _slot_counts: Array[Label] = []

func _ready() -> void:
	_resolve_nodes()
	_build_inventory_panel()

func _process(_delta: float) -> void:
	if _player == null or _world == null or not is_instance_valid(_player) or not is_instance_valid(_world):
		_resolve_nodes()
		if _player == null or _world == null:
			return

	if _player.has_method("get_stamina") and _player.has_method("get_max_stamina"):
		stamina_bar.max_value = _player.get_max_stamina()
		stamina_bar.value = _player.get_stamina()

	var progress := Vector2i(0, 3)
	if _world.has_method("get_harvest_progress"):
		progress = _world.get_harvest_progress()
	var count := progress.x
	var goal := progress.y
	if count >= goal:
		objective_label.text = "Colheitas: %d/%d - Objetivo concluído!" % [count, goal]
	else:
		objective_label.text = "Colheitas: %d/%d" % [count, goal]

	var prompt := ""
	if _player.has_method("get_interaction_prompt"):
		prompt = _player.get_interaction_prompt()
	elif _player.get("current_prompt") != null:
		prompt = str(_player.current_prompt)
	prompt_label.visible = prompt != ""
	prompt_label.text = prompt

	var info := {}
	if _player.has_method("get_target_info"):
		info = _player.get_target_info()
	if info.is_empty():
		target_label.visible = false
	else:
		var lines: Array[String] = []
		if info.has("name"):
			lines.append(str(info["name"]))
		if info.has("status"):
			lines.append(str(info["status"]))
		if info.has("action"):
			lines.append(str(info["action"]))
		target_label.text = "\n".join(lines)
		target_label.visible = true

	_update_inventory()

func _resolve_nodes() -> void:
	var root := get_tree().current_scene
	if root == null:
		return
	if _player == null or not is_instance_valid(_player):
		_player = root.find_child("Player", true, false)
	if _world == null or not is_instance_valid(_world):
		_world = root.find_child("World", true, false)

func _build_inventory_panel() -> void:
	_inv_panel = Control.new()
	_inv_panel.name = "InventoryPanel"
	_inv_panel.anchor_left = 0.0
	_inv_panel.anchor_top = 1.0
	_inv_panel.anchor_right = 0.0
	_inv_panel.anchor_bottom = 1.0
	_inv_panel.offset_left = 16.0
	_inv_panel.offset_top = -150.0
	_inv_panel.offset_right = 640.0
	_inv_panel.offset_bottom = -12.0
	add_child(_inv_panel)

	var bg := Panel.new()
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var bg_sb := StyleBoxFlat.new()
	bg_sb.bg_color = Color(0.05, 0.09, 0.07, 0.88)
	bg_sb.corner_radius_top_left = 8
	bg_sb.corner_radius_top_right = 8
	bg_sb.corner_radius_bottom_left = 8
	bg_sb.corner_radius_bottom_right = 8
	bg_sb.border_width_top = 1
	bg_sb.border_color = Color(0.30, 0.45, 0.32, 0.8)
	bg.add_theme_stylebox_override("panel", bg_sb)
	_inv_panel.add_child(bg)

	var title := Label.new()
	title.text = "INVENTÁRIO"
	title.position = Vector2(12, 7)
	title.add_theme_font_size_override("font_size", 15)
	title.add_theme_color_override("font_color", Color(0.95, 0.96, 0.88, 1))
	title.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
	title.add_theme_constant_override("outline_size", 3)
	_inv_panel.add_child(title)

	var legend := Label.new()
	legend.text = "1-4 sementes  |  5-8 colheitas"
	legend.position = Vector2(118, 10)
	legend.add_theme_font_size_override("font_size", 11)
	legend.add_theme_color_override("font_color", Color(0.66, 0.74, 0.65, 1))
	_inv_panel.add_child(legend)

	_selected_label = Label.new()
	_selected_label.position = Vector2(12, 27)
	_selected_label.add_theme_font_size_override("font_size", 12)
	_selected_label.add_theme_color_override("font_color", Color(1.0, 0.88, 0.45, 1))
	_selected_label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
	_selected_label.add_theme_constant_override("outline_size", 3)
	_inv_panel.add_child(_selected_label)

	var line := ColorRect.new()
	line.position = Vector2(12, 46)
	line.size = Vector2(612, 1)
	line.color = Color(0.32, 0.46, 0.34, 0.7)
	_inv_panel.add_child(line)

	var grid := GridContainer.new()
	grid.columns = 8
	grid.position = Vector2(8, 54)
	grid.add_theme_constant_override("h_separation", 4)
	grid.add_theme_constant_override("v_separation", 4)
	_inv_panel.add_child(grid)

	for i in range(INVENTORY_SCRIPT.SLOT_COUNT):
		var panel := PanelContainer.new()
		panel.custom_minimum_size = Vector2(72, 42)
		panel.tooltip_text = INVENTORY_SCRIPT.slot_name(i)
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color(0.13, 0.20, 0.15, 0.95)
		sb.corner_radius_top_left = 5
		sb.corner_radius_top_right = 5
		sb.corner_radius_bottom_left = 5
		sb.corner_radius_bottom_right = 5
		sb.border_width_top = 2
		sb.border_width_bottom = 2
		sb.border_width_left = 2
		sb.border_width_right = 2
		sb.border_color = Color(0.30, 0.38, 0.31, 1)
		panel.add_theme_stylebox_override("panel", sb)
		grid.add_child(panel)

		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 3)
		panel.add_child(row)

		var key := Label.new()
		key.text = str(i + 1)
		key.add_theme_font_size_override("font_size", 11)
		key.add_theme_color_override("font_color", Color(0.70, 0.76, 0.70, 1))
		row.add_child(key)

		var icon := Panel.new()
		icon.custom_minimum_size = Vector2(17, 17)
		var icon_sb := StyleBoxFlat.new()
		icon_sb.bg_color = INVENTORY_SCRIPT.slot_color(i)
		var radius := 9 if INVENTORY_SCRIPT.is_seed_slot(i) else 2
		icon_sb.corner_radius_top_left = radius
		icon_sb.corner_radius_top_right = radius
		icon_sb.corner_radius_bottom_left = radius
		icon_sb.corner_radius_bottom_right = radius
		icon.add_theme_stylebox_override("panel", icon_sb)
		# Brilho pequeno para diferenciar semente (redonda) de produto (quadrado).
		var shine := ColorRect.new()
		shine.anchor_left = 0.5
		shine.anchor_top = 0.5
		shine.anchor_right = 0.5
		shine.anchor_bottom = 0.5
		shine.offset_left = -2.0
		shine.offset_top = -2.0
		shine.offset_right = 3.0
		shine.offset_bottom = 3.0
		shine.color = Color(1, 1, 1, 0.35) if INVENTORY_SCRIPT.is_seed_slot(i) else Color(1, 1, 1, 0.18)
		icon.add_child(shine)
		row.add_child(icon)

		var label := Label.new()
		label.text = "x0"
		label.add_theme_font_size_override("font_size", 12)
		label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
		label.add_theme_constant_override("outline_size", 3)
		row.add_child(label)

		_slot_panels.append(panel)
		_slot_icons.append(icon)
		_slot_counts.append(label)

	_inv_panel.visible = true

func _update_inventory() -> void:
	if _inv_panel == null or not _player.has_method("get_inventory"):
		return
	var inv = _player.get_inventory()
	if inv == null:
		return
	_inv_panel.visible = true
	var selected: int = int(inv.get("selected"))
	for i in range(_slot_counts.size()):
		var amount: int = inv.count(i)
		_slot_counts[i].text = "x%d" % amount
		_slot_counts[i].add_theme_color_override("font_color", Color(1, 1, 1, 1) if amount > 0 else Color(0.55, 0.60, 0.55, 1))
		_slot_icons[i].modulate = Color(1, 1, 1, 1) if amount > 0 else Color(1, 1, 1, 0.35)
		var icon_sb := _slot_icons[i].get_theme_stylebox("panel") as StyleBoxFlat
		if icon_sb != null:
			icon_sb.bg_color = INVENTORY_SCRIPT.slot_color(i)
		var sb := _slot_panels[i].get_theme_stylebox("panel") as StyleBoxFlat
		if sb != null:
			var is_selected := i == selected
			sb.bg_color = Color(0.20, 0.30, 0.20, 1) if is_selected else Color(0.13, 0.20, 0.15, 0.95)
			sb.border_color = Color(1.0, 0.88, 0.35, 1) if is_selected else Color(0.30, 0.38, 0.31, 1)
	if _selected_label != null:
		_selected_label.text = "SELECIONADO: %s  x%d" % [INVENTORY_SCRIPT.slot_name(selected), inv.count(selected)]
