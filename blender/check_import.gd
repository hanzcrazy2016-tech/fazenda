extends SceneTree

func _init():
	var scene = load("res://assets/models/person.glb")
	if scene == null:
		print("LOAD NULL")
		quit()
		return
	var inst = scene.instantiate()
	_print_node(inst, 0)
	quit()

func _print_node(node: Node, depth: int) -> void:
	var indent := "  ".repeat(depth)
	var info := "%s- %s (%s)" % [indent, node.name, node.get_class()]
	if node is Node3D:
		var n := node as Node3D
		info += " pos=%s rot=%s scale=%s" % [n.position, n.rotation_degrees, n.scale]
		if node is VisualInstance3D:
			var vi := node as VisualInstance3D
			var aabb := vi.get_aabb()
			info += " aabb_pos=%s aabb_size=%s visible=%s" % [aabb.position, aabb.size, vi.visible]
		if node is MeshInstance3D:
			var mi := node as MeshInstance3D
			info += " mesh=%s" % [mi.mesh != null]
	print(info)
	for c in node.get_children():
		_print_node(c, depth + 1)
