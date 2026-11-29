extends CanvasLayer

const INVENTORY_SCRIPT := preload("res://scripts/inventory.gd")

@onready var objective_label: Label = $HUD/ObjectiveLabel
@onready var stamina_bar: ProgressBar = $HUD/StaminaBar
@onready var prompt_label: Label = $PromptLabel
@onready var target_label: Label = $TargetLabel

var _player: Node
var _world: Node
var _inv_panel: Control
var _slot_panels: Array[PanelContainer] = []
var _slot_icons: Array[ColorRect] = []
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
	_inv_panel.offset_top = -140.0
	_inv_panel.offset_right = 466.0
	_inv_panel.offset_bottom = -16.0
	add_child(_inv_panel)

	var bg := ColorRect.new()
	bg.color = Color(0.06, 0.10, 0.08, 0.85)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_inv_panel.add_child(bg)

	var title := Label.new()
	title.text = "INVENTÁRIO  (E: fechar  |  1-8: selecionar)"
	title.position = Vector2(10, 6)
	title.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.8))
	title.add_theme_constant_override("outline_size", 3)
	_inv_panel.add_child(title)

	var grid := GridContainer.new()
	grid.columns = 4
	grid.position = Vector2(10, 30)
	grid.add_theme_constant_override("h_separation", 6)
	grid.add_theme_constant_override("v_separation", 6)
	_inv_panel.add_child(grid)

	for i in range(INVENTORY_SCRIPT.SLOT_COUNT):
		var panel := PanelContainer.new()
		panel.custom_minimum_size = Vector2(106, 38)
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color(0.16, 0.22, 0.18, 0.95)
		sb.border_width_left = 2
		sb.border_width_top = 2
		sb.border_width_right = 2
		sb.border_width_bottom = 2
		sb.border_color = Color(0.35, 0.40, 0.35, 1)
		panel.add_theme_stylebox_override("panel", sb)
		grid.add_child(panel)

		var row := HBoxContainer.new()
		panel.add_child(row)

		var icon := ColorRect.new()
		icon.custom_minimum_size = Vector2(20, 20)
		icon.color = INVENTORY_SCRIPT.slot_color(i)
		row.add_child(icon)

		var label := Label.new()
		label.text = "0"
		label.add_theme_color_override("font_outline_color", Color(0, 0, 0, 0.9))
		label.add_theme_constant_override("outline_size", 3)
		row.add_child(label)

		_slot_panels.append(panel)
		_slot_icons.append(icon)
		_slot_counts.append(label)

	_inv_panel.visible = false

func _update_inventory() -> void:
	if _inv_panel == null or not _player.has_method("get_inventory"):
		return
	var inv = _player.get_inventory()
	if inv == null:
		return
	_inv_panel.visible = bool(inv.get("open"))
	if not _inv_panel.visible:
		return
	for i in range(_slot_counts.size()):
		_slot_counts[i].text = "%d  %s" % [inv.count(i), INVENTORY_SCRIPT.slot_name(i)]
		_slot_icons[i].color = INVENTORY_SCRIPT.slot_color(i)
		var sb := _slot_panels[i].get_theme_stylebox("panel") as StyleBoxFlat
		if sb != null:
			sb.border_color = Color(1.0, 0.9, 0.4, 1) if i == int(inv.get("selected")) else Color(0.35, 0.40, 0.35, 1)
