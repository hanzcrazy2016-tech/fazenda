# Clean the actual exported glb by reimporting and removing Icosphere, then export again
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=r"D:\Opencode\Games\Fazenda\assets\models\person.glb")
for ob in list(bpy.data.objects):
    if ob.name == 'Icosphere' or ob.type not in {'ARMATURE','MESH'}:
        bpy.data.objects.remove(ob, do_unlink=True)
# keep only mesh attached to armature
arm = next((o for o in bpy.data.objects if o.type=='ARMATURE'), None)
for ob in list(bpy.data.objects):
    if ob.type=='MESH' and not (arm and ob.parent==arm):
        bpy.data.objects.remove(ob, do_unlink=True)
print([(o.name,o.type) for o in bpy.data.objects])
print([a.name for a in bpy.data.actions])
bpy.ops.export_scene.gltf(filepath=r"D:\Opencode\Games\Fazenda\assets\models\person.glb", export_format='GLB', export_animations=True, export_skins=True)
print('ok')
