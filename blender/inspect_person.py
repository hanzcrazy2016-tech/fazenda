import bpy

BLEND_IN = r"C:\Users\maico\Documents\person.blend"

bpy.ops.wm.open_mainfile(filepath=BLEND_IN)

print("=== OBJETOS ===")
for ob in bpy.data.objects:
    print(f"- {ob.name} | tipo={ob.type} | pais={ob.parent.name if ob.parent else None} | colecao={ob.users_collection[0].name if ob.users_collection else 'nenhuma'}")
    if ob.type == 'MESH':
        print(f"    vertices={len(ob.data.vertices)} materiais={len(ob.data.materials)}")
    if ob.type == 'ARMATURE':
        print(f"    ossos={[b.name for b in ob.data.bones]}")

print("\n=== MATERIAIS ===")
for m in bpy.data.materials:
    print(f"- {m.name} | nodes={len(m.node_tree.nodes) if m.use_nodes and m.node_tree else 'sem uso_nodes'}")

print("\n=== ANIMACOES/ACTIONS ===")
for ac in bpy.data.actions:
    print(f"- {ac.name} | quadros={ac.frame_range if hasattr(ac,'frame_range') else '?'}")
    for fc in ac.fcurves:
        print(f"    curva: {fc.data_path} | {fc.array_index}")

print("\n=== ARMATURES ===")
for ob in bpy.data.objects:
    if ob.type == 'ARMATURE':
        print(f"- {ob.name}")
        for b in ob.pose.bones:
            print(f"    pose bone: {b.name} | parent={b.parent.name if b.parent else None} | rot={b.rotation_quaternion} | loc={b.location}")

print("\n=== CENA ===")
print(f"frame_start={bpy.context.scene.frame_start} frame_end={bpy.context.scene.frame_end} fps={bpy.context.scene.render.fps}")

print("\n=== COLECOES ===")
for col in bpy.data.collections:
    print(f"- {col.name} | objetos={[o.name for o in col.objects]}")

print("\nFim da inspecao.")
