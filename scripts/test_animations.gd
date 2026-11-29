extends SceneTree

const CLIPS := ["Idle", "Walk", "Run", "JumpStart", "Jump", "Fall", "Land", "Plant", "Harvest"]
const LOOP_CLIPS := ["Idle", "Walk", "Run", "Jump", "Fall"]
const ONE_SHOTS := ["JumpStart", "Land", "Plant", "Harvest"]
# Contrato de duração (design doc). A importação GLB já absorve o offset de um
# frame da base de tempo (ver ledger do SDD); a tolerância cobre ~1 frame @30 fps.
const CLIP_LENGTHS := {
	"Idle": 1.0,
	"Walk": 0.8,
	"Run": 0.533,
	"JumpStart": 0.2,
	"Jump": 0.3,
	"Fall": 0.3,
	"Land": 0.2,
	"Plant": 0.6,
	"Harvest": 0.7,
}
const LENGTH_TOLERANCE := 0.05
const LOCOMOTION := ["Walk", "Run"]

var _failures: Array[String] = []
var _player
var _anim: AnimationPlayer
var _world


func _init() -> void:
	var scene_res = load("res://scenes/Main.tscn")
	if scene_res == null:
		_fail("no Main.tscn")
		_finish()
		return
	var scene = scene_res.instantiate()
	root.add_child(scene)
	await process_frame

	_player = scene.find_child("Player", true, false)
	if _player == null:
		_fail("no Player in Main.tscn")
		_finish()
		return
	_world = scene.find_child("World", true, false)

	var players: Array = _player.find_children("*", "AnimationPlayer", true, false)
	if players.is_empty():
		_fail("no AnimationPlayer under Player")
		_finish()
		return
	_anim = players[0] as AnimationPlayer

	_check_clips()
	await _check_spawn_and_clip_lengths()
	if not await _wait_grounded(180):
		_fail("player never settled on the floor")

	await _check_jump_during_plant()
	if not await _wait_grounded(180):
		_fail("player never landed after jump (floor=%s act=%s timer=%s y=%s)" % [_player.is_on_floor(), _player.action_name, _player.action_timer, _player.global_position.y])

	await _check_invalid_interactions()
	if not await _wait_grounded(180):
		_fail("player never settled on the floor after teleports")

	await _check_held_movement()
	await _check_acted_plot_cleared()

	_finish()

func _check_clips() -> void:
	# Check the declared initial value on a fresh instance before any physics frame.
	var player_script = load("res://scripts/player.gd")
	if player_script != null:
		var fresh = player_script.new()
		if bool(fresh.get("was_on_floor")) != true:
			_fail("was_on_floor must start true (no Land at spawn)")
		fresh.free()

	for name in CLIPS:
		if not _anim.has_animation(name):
			_fail("missing clip: " + name)

	for name in LOOP_CLIPS:
		if not _anim.has_animation(name):
			continue
		_player._play_anim(name)
		if _anim.get_animation(name).loop_mode != Animation.LOOP_LINEAR:
			_fail(name + " must be LOOP_LINEAR")

	for name in ONE_SHOTS:
		if not _anim.has_animation(name):
			continue
		_player._play_anim(name)
		if _anim.get_animation(name).loop_mode != Animation.LOOP_NONE:
			_fail(name + " must be LOOP_NONE")

func _check_spawn_and_clip_lengths() -> void:
	# No Land on the first frames after spawn (the character starts on the floor).
	for i in range(3):
		await physics_frame
		if _player.action_name == "Land" or _anim.current_animation == "Land":
			_fail("Land must not fire in the first frames after spawn")

	# Clip lengths, with tolerance for the known one-frame GLB time-base offset.
	for name in CLIP_LENGTHS.keys():
		if not _anim.has_animation(name):
			continue
		var expected: float = CLIP_LENGTHS[name]
		var actual: float = _anim.get_animation(name).length
		if absf(actual - expected) > LENGTH_TOLERANCE:
			_fail("%s length %.4f (expected %.3f +/- %.2f)" % [name, actual, expected, LENGTH_TOLERANCE])

func _check_jump_during_plant() -> void:
	_player.play_action("Plant", 0.6)
	if _player.action_name != "Plant" or _anim.current_animation != "Plant":
		_fail("Plant one-shot did not start")
	await _press_key(32)
	# Two awaits: SceneTree coroutines resume at frame start, one frame before
	# the player's _physics_process result is observable.
	await _wait_physics(2)
	if _player.action_name != "JumpStart":
		_fail("jump during Plant must end Plant (action_name=%s)" % _player.action_name)
	if _anim.current_animation != "JumpStart":
		_fail("jump during Plant must start JumpStart in the same frame (anim=%s)" % _anim.current_animation)
	Input.action_release("jump")
	if not await _wait_action_done(60):
		_fail("JumpStart one-shot did not finish")

func _check_invalid_interactions() -> void:
	if _world == null or _world.plots.is_empty():
		_fail("no plots in World")
		return
	var plot = _world.plots[0]
	for p in _world.plots:
		p.player_near = false

	# E on a GROWING plot: no action, no state change, no acted_plot.
	plot.state = 1 # PlotState.GROWING
	plot.grow_timer = 999.0
	plot.player_near = true
	_place_player_near(plot)
	await _press_key(69)
	await _wait_physics(2)
	if _player.action_name != "":
		_fail("E on GROWING plot must leave action_name empty (got %s)" % _player.action_name)
	if plot.state != 1:
		_fail("E on GROWING plot must not change plot state")
	if _player.acted_plot != null:
		_fail("E on GROWING plot must not record acted_plot")
	if _anim.current_animation == "Plant" or _anim.current_animation == "Harvest":
		_fail("E on GROWING plot must not play Plant/Harvest")
	Input.action_release("interact")

	# E with no plot in range: no action at all.
	for p in _world.plots:
		p.player_near = false
	_place_player_at(Vector3(-11.0, 0.7, -10.0))
	await _press_key(69)
	await _wait_physics(2)
	if _player.action_name != "":
		_fail("out-of-range E must leave action_name empty (got %s)" % _player.action_name)
	if _anim.current_animation == "Plant" or _anim.current_animation == "Harvest":
		_fail("out-of-range E must not play Plant/Harvest")
	Input.action_release("interact")

func _check_held_movement() -> void:
	# Um pulo/aterrissagem do teste anterior pode ainda estar ativo.
	if _player.action_timer > 0.0:
		await _wait_action_done(60)
	# Aguarda o aterrissagem disparada pelo pulo anterior terminar antes de
	# verificar a locomoção com o movimento segurado.
	for i in range(40):
		await physics_frame
	Input.action_press("move_forward")
	await _wait_physics(2)
	if not LOCOMOTION.has(_anim.current_animation):
		_fail("held movement must select Walk/Run (got %s)" % _anim.current_animation)

	# A held direction must not cancel Land played on the touchdown frame.
	_player.play_action("Land", 0.2)
	await _wait_physics(2)
	if _player.action_name != "Land":
		_fail("held direction cancelled Land (action_name=%s)" % _player.action_name)
	if _anim.current_animation != "Land":
		_fail("Land must finish while movement is held (anim=%s)" % _anim.current_animation)
	if not await _wait_action_done(60):
		_fail("Land one-shot did not finish")
	await physics_frame
	if not LOCOMOTION.has(_anim.current_animation):
		_fail("held movement must restore locomotion within one frame (got %s)" % _anim.current_animation)
	Input.action_release("move_forward")

func _check_acted_plot_cleared() -> void:
	if _world == null or _world.plots.is_empty():
		return
	var plot = _world.plots[0]
	for p in _world.plots:
		p.player_near = false
	plot.state = 0 # PlotState.EMPTY
	plot.grow_timer = 0.0
	plot.player_near = true
	_place_player_near(plot)
	await _press_key(69)
	await _wait_physics(2)
	if _player.action_name != "Plant":
		_fail("successful E must start Plant (got %s)" % _player.action_name)
	if _player.acted_plot != plot:
		_fail("successful E must record the acted plot")
	Input.action_release("interact")
	if not await _wait_action_done(60):
		_fail("Plant one-shot did not finish")
	await physics_frame
	if _player.acted_plot != null:
		_fail("acted_plot must clear when action_timer reaches 0")

func _press_key(keycode: int) -> void:
	var ev := InputEventKey.new()
	ev.physical_keycode = keycode
	ev.keycode = keycode
	ev.pressed = true
	Input.parse_input_event(ev)
	await process_frame
	var up := InputEventKey.new()
	up.physical_keycode = keycode
	up.keycode = keycode
	up.pressed = false
	Input.parse_input_event(up)

func _place_player_near(plot: Node3D) -> void:
	_place_player_at(plot.global_position + Vector3(0.0, 0.7, 1.2))

func _place_player_at(pos: Vector3) -> void:
	_player.global_position = pos
	_player.velocity = Vector3.ZERO
	_player.action_timer = 0.0
	_player.action_name = ""
	_player.acted_plot = null

func _wait_physics(frames: int) -> void:
	for i in range(frames):
		await physics_frame

func _wait_action_done(max_frames: int) -> bool:
	for i in range(max_frames):
		await physics_frame
		if _player.action_timer <= 0.0:
			return true
	return _player.action_timer <= 0.0

func _wait_grounded(max_frames: int) -> bool:
	for i in range(max_frames):
		await physics_frame
		if _player.is_on_floor() and _player.action_timer <= 0.0 and _player.action_name == "":
			return true
	return false

func _fail(msg: String) -> void:
	_failures.append(msg)
	print("FAIL: " + msg)

func _finish() -> void:
	if _failures.is_empty():
		print("ANIMATION TEST: PASS (clips, lengths, loops, spawn, jump/E precedence, held movement)")
		quit(0)
	else:
		print("ANIMATION TEST: FAIL (%d issues)" % _failures.size())
		quit(1)
