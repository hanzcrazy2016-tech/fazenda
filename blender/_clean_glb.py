import bpy, json, mathutils
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=r"D:\Opencode\Games\Fazenda\assets\models\person.glb")
# remove junk
keep_types = {'ARMATURE','MESH'}
for ob in list(bpy.data.objects):
    if ob.name == 'Icosphere' or (ob.type not in keep_types and ob.type not in {'EMPTY'}):
        bpy.data.objects.remove(ob, do_unlink=True)
# remove empties not in armature hierarchy? keep world? maybe remove
for ob in list(bpy.data.objects):
    if ob.type == 'EMPTY' and ob.name.lower() in ('world','tmpsepuknj1.ply'):
        pass
# better: keep only armature and meshes parented to armature or armature itself
arm = None
for ob in bpy.data.objects:
    if ob.type=='ARMATURE': arm=ob
to_remove=[]
for ob in bpy.data.objects:
    if ob.type=='ARMATURE': continue
    if ob.type=='MESH':
        # keep if descendant of armature or is the main char mesh
        if arm and (ob.parent==arm or ob.name=='tmpsepuknj1.ply'):
            continue
        to_remove.append(ob.name)
    else:
        to_remove.append(ob.name)
for n in to_remove:
    ob=bpy.data.objects.get(n)
    if ob: bpy.data.objects.remove(ob, do_unlink=True)
# also clear materials/images garbage? not necessary
print('REMAIN', [(o.name,o.type,o.parent.name if o.parent else None) for o in bpy.data.objects])
bpy.ops.export_scene.gltf(filepath=r"D:\Opencode\Games\Fazenda\assets\models\person.glb", export_format='GLB', export_animations=True, export_skins=True)
print('EXPORTED')
