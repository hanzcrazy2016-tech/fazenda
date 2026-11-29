extends SceneTree

func _init() -> void:
	var scene = load("res://scenes/Main.tscn").instantiate()
	root.add_child(scene)
	for i in range(30):
		await physics_frame
	var player = scene.find_child("Player", true, false)
	var world = scene.find_child("World", true, false)
	var plot = world.plots[0]
	var failures: Array[String] = []

	var display: String = str(plot.get("display_name")) if plot.get("display_name") != null else ""
	if plot.has_method("get_display_name"):
		display = plot.get_display_name()
	if display != "Canteiro":
		failures.append("plot display name must be 'Canteiro' (got '%s')" % display)

	# Mira uma câmera de teste diretamente para o canteiro.
	var cam := Camera3D.new()
	root.add_child(cam)
	cam.global_position = plot.global_position + Vector3(0.0, 4.0, 0.01)
	cam.look_at(plot.global_position, Vector3.UP)
	player.camera = cam
	await process_frame
	await process_frame
	var info: Dictionary = player.get_target_info()
	if str(info.get("name", "")) != "Canteiro":
		failures.append("target name must be 'Canteiro' (got '%s')" % str(info.get("name", "")))
	if info.has("action"):
		failures.append("target label must not duplicate the interaction action")

	if failures.is_empty():
		print("TARGET UI TEST: PASS")
		quit(0)
	else:
		for f in failures:
			print("FAIL: " + f)
		quit(1)
