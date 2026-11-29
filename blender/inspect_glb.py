import bpy, json, mathutils
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=r"D:\Opencode\Games\Fazenda\assets\models\person.glb")
info={'objects':[]}
for ob in bpy.data.objects:
    o={'name':ob.name,'type':ob.type,'loc':list(ob.location),'scale':list(ob.scale),'parent':ob.parent.name if ob.parent else None}
    if ob.type=='MESH':
        corners=[ob.matrix_world @ mathutils.Vector(c) for c in ob.bound_box]
        xs=[c.x for c in corners]; ys=[c.y for c in corners]; zs=[c.z for c in corners]
        o['bb']={'min':[min(xs),min(ys),min(zs)],'max':[max(xs),max(ys),max(zs)]}
    info['objects'].append(o)
info['actions']=[a.name for a in bpy.data.actions]
print(json.dumps(info))
