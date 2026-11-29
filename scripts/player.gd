@tool
extends CharacterBody3D

@export var speed: float = 5.2
@export var run_speed: float = 8.5
@export var jump_velocity: float = 5.5
@export var rotation_speed: float = 10.0
@export var mouse_sensitivity: float = 0.003
@export var acceleration: float = 14.0
@export var deceleration: float = 16.0
@export var air_control: float = 0.55
@export var coyote_time: float = 0.12
@export var jump_buffer_time: float = 0.12
@export var fall_gravity_multiplier: float = 1.8
@export var max_stamina: float = 100.0
@export var stamina_run_drain: float = 18.0
@export var stamina_jump_cost: float = 20.0
@export var stamina_recover: float = 22.0
# Ao trocar de direção, a componente perpendicular da velocidade some rápido
# para o personagem não continuar deslizando na direção anterior.
@export var turn_damping: float = 32.0

const MODEL_SCENE := preload("res://assets/models/person.glb")
const ACTION_FX := preload("res://scripts/action_fx.gd")
const INVENTORY_SCRIPT := preload("res://scripts/inventory.gd")

# Contrato fixo de clipes (mesmos nomes exportados do Blender/GLB).
const PLAY_ANIM_IDLE := "Idle"
const PLAY_ANIM_WALK := "Walk"
const PLAY_ANIM_RUN := "Run"
const PLAY_ANIM_JUMP_START := "JumpStart"
const PLAY_ANIM_JUMP := "Jump"
const PLAY_ANIM_FALL := "Fall"
const PLAY_ANIM_LAND := "Land"
const PLAY_ANIM_PLANT := "Plant"
const PLAY_ANIM_HARVEST := "Harvest"

# Only one-shots use LOOP_NONE; locomotion clips always loop.
const ACTION_MAX_TIME := 0.7
const JUMP_START_LOCK := 0.12
const LAND_TIME := 0.2
const PLANT_TIME := 0.6
const HARVEST_TIME := 0.7

var gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity")
const CAM_YAW_DEFAULT := 0.0
const CAM_PITCH_DEFAULT := -0.32
const CAM_DISTANCE_DEFAULT := 3.8
const CAM_ZOOM_MIN := 1.8
const CAM_ZOOM_MAX := 7.0
const CAM_ZOOM_STEP := 0.4

var cam_yaw: float = CAM_YAW_DEFAULT
var cam_pitch: float = CAM_PITCH_DEFAULT
var walk_t: float = 0.0
var idle_t: float = 0.0
var stamina: float = 100.0
var coyote_timer: float = 0.0
var jump_buffer_timer: float = 0.0
# O personagem nasce no chão: isso evita um "Land" no primeiro frame.
var was_on_floor: bool = true
var has_airborne_frame: bool = false
var action_timer: float = 0.0
var action_name: String = ""
# Eventos discretos vindos de _unhandled_input são consumidos no próximo frame físico.
var jump_queued: bool = false
var interact_queued: bool = false
var move_queued: bool = false
# Canteiro que realmente recebeu o E (não apenas o olhado/HUD).
var acted_plot: Node3D = null
var current_prompt: String = ""
var inventory: Inventory = INVENTORY_SCRIPT.new()
var targeted_plot: Node3D = null
var target_info: Dictionary = {}
var _model: Node3D
var _anim: AnimationPlayer

@onready var visual: Node3D = $Visual
@onready var cam_pivot: Node3D = $CameraPivot
@onready var spring_arm: SpringArm3D = $CameraPivot/SpringArm3D
@onready var camera: Camera3D = $CameraPivot/SpringArm3D/Camera3D

func _ready() -> void:
	stamina = max_stamina
	if not Engine.is_editor_hint():
		Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
	_build_character()
	cam_yaw = CAM_YAW_DEFAULT
	cam_pitch = CAM_PITCH_DEFAULT
	if cam_pivot:
		cam_pivot.position = Vector3(0, 1.5, 0)
		cam_pivot.rotation = Vector3(cam_pitch, cam_yaw, 0)
	if spring_arm:
		spring_arm.spring_length = CAM_DISTANCE_DEFAULT
		spring_arm.collision_mask = 0
		spring_arm.position = Vector3.ZERO
		spring_arm.rotation = Vector3.ZERO

func get_stamina() -> float:
	return stamina

func get_max_stamina() -> float:
	return max_stamina

func get_interaction_prompt() -> String:
	return current_prompt

func get_target_info() -> Dictionary:
	return target_info

func get_inventory() -> Inventory:
	return inventory


func _unhandled_input(event: InputEvent) -> void:
	if Engine.is_editor_hint():
		return
	if event.is_pressed() and not event.is_echo():
		if event.is_action("jump"):
			jump_queued = true
		if event.is_action("interact"):
			interact_queued = true
		if event is InputEventKey:
			for i in range(8):
				if event.keycode == KEY_1 + i or event.physical_keycode == KEY_1 + i:
					inventory.select_slot(i)
		if event.is_action("move_forward") or event.is_action("move_back") 			or event.is_action("move_left") or event.is_action("move_right"):
			move_queued = true
	if event is InputEventMouseMotion and Input.get_mouse_mode() == Input.MOUSE_MODE_CAPTURED:
		cam_yaw -= event.relative.x * mouse_sensitivity
		cam_pitch -= event.relative.y * mouse_sensitivity
		cam_pitch = clamp(cam_pitch, -1.55, 0.4)
		cam_pivot.rotation.y = cam_yaw
		cam_pivot.rotation.x = cam_pitch
	if event is InputEventMouseButton and event.pressed and spring_arm:
		if event.button_index == MOUSE_BUTTON_WHEEL_UP:
			spring_arm.spring_length = clamp(spring_arm.spring_length - CAM_ZOOM_STEP, CAM_ZOOM_MIN, CAM_ZOOM_MAX)
		elif event.button_index == MOUSE_BUTTON_WHEEL_DOWN:
			spring_arm.spring_length = clamp(spring_arm.spring_length + CAM_ZOOM_STEP, CAM_ZOOM_MIN, CAM_ZOOM_MAX)
	if event.is_action_pressed("ui_cancel"):
		if Input.get_mouse_mode() == Input.MOUSE_MODE_CAPTURED:
			Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE)
		else:
			Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)

func _physics_process(delta: float) -> void:
	if Engine.is_editor_hint():
		return

	action_timer = max(action_timer - delta, 0.0)
	if action_timer <= 0.0:
		# Um one-shot terminado não deve prender o olhar ao último canteiro.
		acted_plot = null
		action_name = ""

	var on_floor := is_on_floor()
	if on_floor:
		coyote_timer = coyote_time
	elif was_on_floor:
		coyote_timer = coyote_time
	else:
		coyote_timer = max(coyote_timer - delta, 0.0)

	if not on_floor:
		var g := gravity * fall_gravity_multiplier if velocity.y < 0.0 else gravity
		velocity.y -= g * delta

	var input_dir := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var direction := (transform.basis * Vector3(input_dir.x, 0, input_dir.y))
	direction = direction.rotated(Vector3.UP, cam_pivot.global_rotation.y)
	direction.y = 0.0
	var moving := direction.length() > 0.001
	if moving:
		direction = direction.normalized()
	# Só um novo input de movimento cancela o one-shot: manter a direção
	# pressionada não pode cortar o Land (0.2 s) no frame seguinte ao pouso.
	if move_queued:
		move_queued = false
		_cancel_action()

	# JumpStart é só antecipação visual: a velocidade do pulo é aplicada abaixo,
	# neste mesmo frame de física, sem nenhum atraso. O evento veio de
	# _unhandled_input para não ser perdido entre frames físicos.
	if jump_queued:
		jump_queued = false
		jump_buffer_timer = jump_buffer_time
		_cancel_action()
		play_action(PLAY_ANIM_JUMP_START, JUMP_START_LOCK)
	else:
		jump_buffer_timer = max(jump_buffer_timer - delta, 0.0)

	# Reserva o custo de um pulo: o dreno para nesse piso, mas a decisão de
	# correr NÃO pode usar o mesmo limite com ">", senão stamina fica exatamente
	# no piso e o estado oscila Run/Walk a cada frame (parece tremor).
	var run_floor := stamina_jump_cost + 0.1
	var wants_run := Input.is_action_pressed("run") and moving and on_floor and stamina > 0.1
	var current_speed := run_speed if wants_run else speed
	var target_vel := direction * current_speed if moving else Vector3.ZERO
	var accel_rate := acceleration if moving else deceleration
	if not on_floor:
		accel_rate *= air_control
	elif not moving:
		# parada imediata no chão para evitar deslizada
		velocity.x = 0.0
		velocity.z = 0.0
		accel_rate = 0.0
	var horizontal := Vector2(velocity.x, velocity.z)
	if moving and on_floor and accel_rate > 0.0:
		# Mantém o impulso a favor da nova direção, mas corta a componente
		# lateral/antiga rapidamente: sem isso o personagem desliza na direção
		# anterior quando o jogador vira o movimento.
		var target_flat := Vector2(target_vel.x, target_vel.z)
		var forward := target_flat.normalized()
		var along := horizontal.dot(forward)
		if along <= 0.0:
			# Direção invertida (ex.: W -> S): corta o impulso antigo na hora.
			horizontal = Vector2.ZERO
		else:
			var lateral := horizontal - forward * along
			lateral = lateral.move_toward(Vector2.ZERO, turn_damping * delta)
			horizontal = forward * along + lateral
		velocity.x = horizontal.x
		velocity.z = horizontal.y
	if accel_rate > 0.0:
		velocity.x = move_toward(velocity.x, target_vel.x, accel_rate * delta)
		velocity.z = move_toward(velocity.z, target_vel.z, accel_rate * delta)

	if moving:
		# Olhar exatamente para onde o corpo está indo evita o "tilt" quando
		# o jogador corre e troca de direção com WASD.
		visual.rotation.y = atan2(direction.x, direction.z)
	elif action_timer > 0.0 and acted_plot != null and is_instance_valid(acted_plot):
		# Durante Plant/Harvest olha para o canteiro que recebeu o E.
		var to_plot := acted_plot.global_position - global_position
		to_plot.y = 0.0
		if to_plot.length_squared() > 0.0001:
			var plot_rot := atan2(to_plot.x, to_plot.z)
			visual.rotation.y = lerp_angle(visual.rotation.y, plot_rot, rotation_speed * delta)
	elif targeted_plot != null and is_instance_valid(targeted_plot):
		# Fora de uma ação, o olhar idle segue o alvo normal (HUD/mira).
		var to_plot := targeted_plot.global_position - global_position
		to_plot.y = 0.0
		if to_plot.length_squared() > 0.0001:
			var plot_rot := atan2(to_plot.x, to_plot.z)
			visual.rotation.y = lerp_angle(visual.rotation.y, plot_rot, rotation_speed * delta)

	var can_jump := jump_buffer_timer > 0.0 and (on_floor or coyote_timer > 0.0) and stamina >= stamina_jump_cost
	if can_jump:
		velocity.y = jump_velocity
		jump_buffer_timer = 0.0
		coyote_timer = 0.0
		stamina = max(stamina - stamina_jump_cost, 0.0)
		on_floor = false

	if wants_run:
		stamina = max(stamina - stamina_run_drain * delta, run_floor)
	else:
		stamina = min(stamina + stamina_recover * delta, max_stamina)

	# Sair do chão cancela qualquer one-shot em andamento — exceto o JumpStart,
	# que é disparado justamente pelo pulo e deve manter seu lock visual curto.
	if was_on_floor and not on_floor and action_name != PLAY_ANIM_JUMP_START:
		_cancel_action()

	# A aterrissagem é detectada antes do E: se o jogador interagir no frame
	# do pouso, o Plant/Harvest do E tem prioridade sobre o Land.
	if not on_floor:
		has_airborne_frame = true
	elif has_airborne_frame:
		has_airborne_frame = false
		if action_timer <= 0.0:
			play_action(PLAY_ANIM_LAND, LAND_TIME)

	_update_interaction()

	# Locomoção nunca sobrescreve um one-shot ativo.
	if action_timer <= 0.0:
		if not on_floor:
			_play_anim(PLAY_ANIM_JUMP if velocity.y > 0.0 else PLAY_ANIM_FALL)
			if _anim:
				_anim.speed_scale = 1.0
		elif moving:
			_play_anim(PLAY_ANIM_RUN if wants_run else PLAY_ANIM_WALK)
			if _anim:
				_anim.speed_scale = 1.0
		else:
			_play_anim(PLAY_ANIM_IDLE)
			if _anim:
				_anim.speed_scale = 1.0

	was_on_floor = on_floor
	move_and_slide()

func _update_interaction() -> void:
	current_prompt = ""
	# Qualquer E cancela o one-shot atual, mesmo sem canteiro válido por perto.
	var interact_pressed := interact_queued
	if interact_pressed:
		interact_queued = false
		_cancel_action()
	var world := get_parent().get_node_or_null("World")
	if world == null or not world.has_method("get_nearest_interactable_plot"):
		return
	var plot: Node3D = null
	if targeted_plot != null and is_instance_valid(targeted_plot) and targeted_plot.has_method("can_interact") and targeted_plot.can_interact() and global_position.distance_to(targeted_plot.global_position) <= 2.2:
		plot = targeted_plot
	else:
		plot = world.get_nearest_interactable_plot(global_position, 2.2) as Node3D
	if plot == null or not is_instance_valid(plot) or not plot.has_method("get_prompt"):
		return
	var display_plot: Node3D = plot
	if targeted_plot != null and is_instance_valid(targeted_plot) and global_position.distance_to(targeted_plot.global_position) <= 2.2:
		display_plot = targeted_plot
	var kind: int = int(plot.get("kind"))
	if display_plot.get("state") == 0:
		var selected: int = int(inventory.get("selected"))
		if selected >= 0 and selected < 4:
			kind = selected
			current_prompt = "F: Plantar " + INVENTORY_SCRIPT.CROP_NAMES[kind]
			if inventory.seed_count(kind) <= 0:
				current_prompt = "Sem semente de " + INVENTORY_SCRIPT.CROP_NAMES[kind]
		else:
			current_prompt = "Selecione uma semente (1-4)"
	else:
		current_prompt = display_plot.get_prompt()
	if not interact_pressed:
		return
	if not (plot.has_method("can_interact") and plot.can_interact()):
		return
	if plot.get("state") == 0:
		var selected: int = int(inventory.get("selected"))
		if selected < 0 or selected > 3:
			current_prompt = "Selecione uma semente (1-4)"
			return
		kind = selected
		if inventory.seed_count(kind) <= 0:
			current_prompt = "Sem semente de " + INVENTORY_SCRIPT.CROP_NAMES[kind]
			return
		if plot.has_method("set_kind"):
			plot.set_kind(kind)
	var result: Variant = plot.interact(self)
	var action: String = ""
	if result is String:
		action = result
	if action == PLAY_ANIM_PLANT:
		inventory.consume_seed(kind)
		acted_plot = plot
		play_action(PLAY_ANIM_PLANT, PLANT_TIME)
	elif action == PLAY_ANIM_HARVEST:
		inventory.add_harvest(kind, 1)
		inventory.add_seed(kind, 1)
		acted_plot = plot
		play_action(PLAY_ANIM_HARVEST, HARVEST_TIME)
		ACTION_FX.harvest_pop(plot.global_position)
	current_prompt = plot.get_prompt()

func _process(delta: float) -> void:
	if Engine.is_editor_hint():
		if _anim and _anim.has_animation(PLAY_ANIM_IDLE):
			if _anim.current_animation != PLAY_ANIM_IDLE:
				_anim.play(PLAY_ANIM_IDLE)
		return
	_update_target()

func _update_target() -> void:
	target_info.clear()
	targeted_plot = null
	if camera == null or get_world_3d() == null:
		return
	var from := camera.global_position
	var to := from - camera.global_transform.basis.z * 12.0
	var query := PhysicsRayQueryParameters3D.create(from, to)
	query.collide_with_areas = true
	query.collide_with_bodies = true
	query.exclude = [get_rid()]
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty():
		return
	var collider: Object = hit.get("collider")
	var node := collider as Node
	if collider is Area3D:
		node = collider.get_parent()
	if node == null:
		return
	var owner := node
	while owner != null:
		if owner.has_method("get_display_name") or owner.has_meta("display_name"):
			break
		owner = owner.get_parent()
	if owner == null:
		return
	if owner.has_method("get_crop_name"):
		targeted_plot = owner as Node3D
		target_info["name"] = owner.get_display_name()
		var st: int = owner.get("state")
		if st == 0:
			target_info["status"] = "Canteiro vazio"
		elif st == 1:
			target_info["status"] = "Crescendo..."
		elif st == 2:
			target_info["status"] = "Pronto para colher"
		# A ação fica só no PromptLabel (player.gd:_update_interaction) para
		# evitar duas frases diferentes no centro e na parte inferior da tela.
	else:
		var dn := ""
		if owner.has_method("get_display_name"):
			dn = owner.get_display_name()
		elif owner.has_meta("display_name"):
			dn = str(owner.get_meta("display_name"))
		if dn != "":
			target_info["name"] = dn

# Estado de ação: um one-shot segura a locomoção até o timer acabar.
# O timer é sempre limitado a ACTION_MAX_TIME (0.7 s).
func play_action(name: String, duration: float) -> void:
	if Engine.is_editor_hint():
		return
	action_name = name
	action_timer = clampf(duration, 0.0, ACTION_MAX_TIME)
	_play_anim(name, true)
	if _anim:
		_anim.speed_scale = 1.0

func _cancel_action() -> void:
	action_timer = 0.0
	action_name = ""

func _is_one_shot(anim_name: String) -> bool:
	return anim_name == PLAY_ANIM_JUMP_START or anim_name == PLAY_ANIM_LAND \
		or anim_name == PLAY_ANIM_PLANT or anim_name == PLAY_ANIM_HARVEST \
		or anim_name.to_lower().contains("jumpstart")

func _loop_mode_for(anim_name: String) -> int:
	return Animation.LOOP_NONE if _is_one_shot(anim_name) else Animation.LOOP_LINEAR

func _resolve_clip(anim_name: String) -> String:
	if _anim == null:
		return ""
	if _anim.has_animation(anim_name):
		return anim_name
	var needle := anim_name.to_lower()
	for a in _anim.get_animation_list():
		if a.to_lower() == needle:
			return a
	# Fallback tolerante a sufixos de export, mas nunca confunde "Jump" com "JumpStart".
	for a in _anim.get_animation_list():
		var lower := a.to_lower()
		if not lower.contains(needle):
			continue
		if needle == "jumpstart":
			if not lower.contains("jumpstart"):
				continue
		elif lower.contains("jumpstart"):
			continue
		return a
	return ""

func _play_anim(anim_name: String, one_shot: bool = false) -> void:
	if _anim == null:
		return
	var clip := _resolve_clip(anim_name)
	if clip == "":
		return
	var a := _anim.get_animation(clip)
	if a:
		# Nunca forçar LOOP_LINEAR em um one-shot.
		a.loop_mode = Animation.LOOP_NONE if one_shot else _loop_mode_for(clip)
	# play() ignora um clipe já em reprodução; um one-shot repetido precisa
	# reiniciar do quadro 0 (o 2º arg de play é custom_blend, não "restart").
	if one_shot:
		_anim.stop()
		_anim.play(clip)
	elif _anim.current_animation != clip or not _anim.is_playing():
		_anim.play(clip)

func _find_animation_player(node: Node) -> AnimationPlayer:
	if node is AnimationPlayer:
		return node
	for child in node.get_children():
		var found := _find_animation_player(child)
		if found:
			return found
	return null

func _build_character() -> void:
	for c in visual.get_children():
		c.free()
	_model = null
	_anim = null

	if MODEL_SCENE == null:
		return
	var inst := MODEL_SCENE.instantiate()
	inst.name = "PersonModel"
	visual.add_child(inst)
	_model = inst
	_fit_model(inst)

	_anim = _find_animation_player(inst)
	if _anim:
		for aname in _anim.get_animation_list():
			var a := _anim.get_animation(aname)
			if a:
				a.loop_mode = _loop_mode_for(aname)
		_play_anim(PLAY_ANIM_IDLE)

func _fit_model(inst: Node3D) -> void:
	# Auto-fit imported model in Visual-local space: feet at y=0, centered XZ, target height ~1.7m.
	inst.rotation = Vector3.ZERO
	inst.scale = Vector3.ONE
	inst.position = Vector3.ZERO
	var aabb := _combined_aabb_local(inst, visual)
	var size := aabb.size
	if size.y <= 0.001:
		return
	var target_h := 1.7
	var s := target_h / size.y
	inst.scale = Vector3.ONE * s
	aabb = _combined_aabb_local(inst, visual)
	var center := aabb.position + aabb.size * 0.5
	inst.position += Vector3(-center.x, -aabb.position.y, -center.z)

func _combined_aabb_local(node: Node, relative_to: Node3D) -> AABB:
	var found := false
	var result := AABB()
	var inv := relative_to.global_transform.affine_inverse()
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		var aabb := mi.get_aabb()
		if aabb.size.length() > 0.0001:
			var xf := inv * mi.global_transform
			var corners := [
				xf * aabb.position,
				xf * (aabb.position + Vector3(aabb.size.x, 0, 0)),
				xf * (aabb.position + Vector3(0, aabb.size.y, 0)),
				xf * (aabb.position + Vector3(0, 0, aabb.size.z)),
				xf * (aabb.position + Vector3(aabb.size.x, aabb.size.y, 0)),
				xf * (aabb.position + Vector3(aabb.size.x, 0, aabb.size.z)),
				xf * (aabb.position + Vector3(0, aabb.size.y, aabb.size.z)),
				xf * (aabb.position + aabb.size),
			]
			result = AABB(corners[0], Vector3.ZERO)
			for p in corners:
				result = result.expand(p)
			found = true
	for child in node.get_children():
		var child_aabb := _combined_aabb_local(child, relative_to)
		if child_aabb.size.length() <= 0.0001:
			continue
		if not found:
			result = child_aabb
			found = true
		else:
			result = result.merge(child_aabb)
	if not found:
		return AABB(Vector3.ZERO, Vector3.ZERO)
	return result
