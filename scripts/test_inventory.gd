extends SceneTree

func _init() -> void:
	var scene = load("res://scenes/Main.tscn").instantiate()
	root.add_child(scene)
	for i in range(30):
		await physics_frame
	var player = scene.find_child("Player", true, false)
	var world = scene.find_child("World", true, false)
	var inv = player.get_inventory()
	# Desliga a mira para o raycast nao sobrescrever o canteiro alvo do teste.
	player.camera = null
	var failures: Array[String] = []

	for i in range(4):
		if inv.seed_count(i) != 3:
			failures.append("initial seed %d must be 3" % i)

	if world.plots.is_empty():
		failures.append("no plots")
	else:
		var plot = world.plots[0]
		# Seleciona a semente de alface (slot 3) e verifica que o canteiro adota esse tipo.
		await _press(51)
		var kind: int = 2
		for p in world.plots:
			p.player_near = false
		plot.player_near = true
		player.targeted_plot = plot
		plot.state = 0
		player.global_position = plot.global_position + Vector3(0, 0.7, 1.0)
		var before: int = inv.seed_count(kind)
		player.interact_queued = true
		player._update_interaction()
		if plot.state != 1:
			failures.append("F on EMPTY plot must plant")
		if int(plot.get("kind")) != kind:
			failures.append("planted crop must follow selected seed")
		if inv.seed_count(kind) != before - 1:
			failures.append("plant must consume one seed")

		plot.state = 2
		# O rebuild do canteiro recria a Area3D, então o "perto" precisa ser
		# reafirmado antes de interagir de novo.
		plot.player_near = true
		player.targeted_plot = plot
		var seeds_before: int = inv.seed_count(kind)
		var harvest_before: int = inv.count(4 + kind)
		player.interact_queued = true
		player._update_interaction()
		if plot.state != 0:
			failures.append("F on READY plot must harvest")
		if inv.count(4 + kind) != harvest_before + 1:
			failures.append("harvest must add one crop")
		if inv.seed_count(kind) != seeds_before + 1:
			failures.append("harvest must return one seed")

	await _press(51)
	await process_frame
	if int(inv.get("selected")) != 2:
		failures.append("key 3 must select slot 2")

	if failures.is_empty():
		print("INVENTORY TEST: PASS")
		quit(0)
	else:
		for f in failures:
			print("FAIL: " + f)
		quit(1)

func _press(keycode: int) -> void:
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
	await process_frame
