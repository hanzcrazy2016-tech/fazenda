extends CanvasLayer

@onready var objective_label: Label = $HUD/ObjectiveLabel
@onready var stamina_bar: ProgressBar = $HUD/StaminaBar
@onready var prompt_label: Label = $PromptLabel
@onready var target_label: Label = $TargetLabel

var _player: Node
var _world: Node

func _ready() -> void:
	_resolve_nodes()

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

func _resolve_nodes() -> void:
	var root := get_tree().current_scene
	if root == null:
		return
	if _player == null or not is_instance_valid(_player):
		_player = root.find_child("Player", true, false)
	if _world == null or not is_instance_valid(_world):
		_world = root.find_child("World", true, false)
