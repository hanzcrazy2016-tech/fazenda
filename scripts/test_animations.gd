extends SceneTree

const CLIPS := ["Idle", "Walk", "Run", "JumpStart", "Jump", "Fall", "Land", "Plant", "Harvest"]
const LOOP_CLIPS := ["Idle", "Walk", "Run", "Jump", "Fall"]
const ONE_SHOTS := ["JumpStart", "Land", "Plant", "Harvest"]

var _failures: Array[String] = []

func _init() -> void:
	var scene_res = load("res://scenes/Main.tscn")
	if scene_res == null:
		_fail("no Main.tscn")
		_finish()
		return
	var scene = scene_res.instantiate()
	root.add_child(scene)
	await process_frame

	var player = scene.find_child("Player", true, false)
	if player == null:
		_fail("no Player in Main.tscn")
		_finish()
		return

	# Check the declared initial value on a fresh instance before any physics frame.
	var player_script = load("res://scripts/player.gd")
	if player_script != null:
		var fresh = player_script.new()
		if bool(fresh.get("was_on_floor")) != true:
			_fail("was_on_floor must start true (no Land at spawn)")
		fresh.free()

	var players: Array = player.find_children("*", "AnimationPlayer", true, false)
	if players.is_empty():
		_fail("no AnimationPlayer under Player")
		_finish()
		return
	var anim: AnimationPlayer = players[0] as AnimationPlayer

	for name in CLIPS:
		if not anim.has_animation(name):
			_fail("missing clip: " + name)

	for name in LOOP_CLIPS:
		if not anim.has_animation(name):
			continue
		player._play_anim(name)
		if anim.get_animation(name).loop_mode != Animation.LOOP_LINEAR:
			_fail(name + " must be LOOP_LINEAR")

	for name in ONE_SHOTS:
		if not anim.has_animation(name):
			continue
		player._play_anim(name)
		if anim.get_animation(name).loop_mode != Animation.LOOP_NONE:
			_fail(name + " must be LOOP_NONE")

	_finish()

func _fail(msg: String) -> void:
	_failures.append(msg)
	print("FAIL: " + msg)

func _finish() -> void:
	if _failures.is_empty():
		print("ANIMATION TEST: PASS (9 clips, loops and one-shots verified)")
		quit(0)
	else:
		print("ANIMATION TEST: FAIL (%d issues)" % _failures.size())
		quit(1)
