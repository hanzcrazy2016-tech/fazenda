import bpy

BLEND_IN  = r"C:\Users\maico\Documents\person_animated.blend"
BLEND_OUT = r"C:\Users\maico\Documents\person_clean.blend"
GLB_OUT   = r"D:\Opencode\Games\Fazenda\assets\models\person.glb"

bpy.ops.wm.open_mainfile(filepath=BLEND_IN)

arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
keep = set()
if arm:
    keep.add(arm.name)
    for ob in bpy.data.objects:
        if ob.type == 'MESH':
            cur = ob
            while cur:
                if cur == arm:
                    keep.add(ob.name)
                    break
                cur = cur.parent

print("KEEP", keep)

# Ensure object mode context
if bpy.context.object and bpy.context.object.mode != 'OBJECT':
    bpy.ops.object.mode_set(mode='OBJECT')

for ob in list(bpy.data.objects):
    if ob.name not in keep:
        bpy.data.objects.remove(ob, do_unlink=True)

# Purge orphans
for _ in range(5):
    try:
        bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
    except Exception as e:
        print("PURGE ERR", e)
        break

print("AFTER", [(o.name, o.type, o.parent.name if o.parent else None) for o in bpy.data.objects])
print("ACTIONS", [a.name for a in bpy.data.actions])

bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
bpy.ops.export_scene.gltf(filepath=GLB_OUT, export_format='GLB', export_animations=True, export_skins=True)
print("SAVED", BLEND_OUT)
print("EXPORTED", GLB_OUT)
print("DONE")
