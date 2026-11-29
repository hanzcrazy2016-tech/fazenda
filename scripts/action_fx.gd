extends Node

# Feedback puramente visual da colheita. Não altera estado de gameplay algum:
# cria um anel curto na posição do canteiro e se libera sozinho ao terminar.
static func harvest_pop(at: Vector3) -> void:
	var tree := Engine.get_main_loop() as SceneTree
	if tree == null or tree.root == null:
		return

	var holder := Node3D.new()
	holder.name = "HarvestPop"
	tree.root.add_child(holder)
	# position (local) evita get_global_transform() antes do root entrar na árvore.
	holder.position = at + Vector3(0.0, 0.5, 0.0)
	# TorusMesh já nasce no plano XZ; não girar o holder.

	var ring := MeshInstance3D.new()
	var mesh := TorusMesh.new()
	mesh.inner_radius = 0.16
	mesh.outer_radius = 0.22
	mesh.rings = 20
	mesh.ring_segments = 8
	ring.mesh = mesh

	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(1.0, 0.88, 0.30, 0.9)
	mat.emission_enabled = true
	mat.emission = Color(1.0, 0.72, 0.18)
	mat.emission_energy_multiplier = 1.8
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ring.material_override = mat
	holder.add_child(ring)

	var tween := holder.create_tween()
	tween.set_parallel(true)
	tween.tween_property(ring, "scale", Vector3.ONE * 3.0, 0.35) \
		.set_ease(Tween.EASE_OUT).set_trans(Tween.TRANS_QUAD)
	tween.tween_property(mat, "albedo_color:a", 0.0, 0.35) \
		.set_ease(Tween.EASE_OUT)
	tween.chain().tween_callback(holder.queue_free)
