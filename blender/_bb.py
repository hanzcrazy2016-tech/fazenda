import bpy, json, mathutils
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=r"D:\Opencode\Games\Fazenda\assets\models\person.glb")
for ob in bpy.data.objects:
    if ob.type=='MESH':
        corners=[ob.matrix_world @ mathutils.Vector(c) for c in ob.bound_box]
        xs=[c.x for c in corners]; ys=[c.y for c in corners]; zs=[c.z for c in corners]
        bb={'min':[min(xs),min(ys),min(zs)],'max':[max(xs),max(ys),max(zs)]}
        center=[(bb['min'][i]+bb['max'][i])/2 for i in range(3)]
        print(json.dumps({'name':ob.name,'bb':bb,'center':center,'dims':[bb['max'][i]-bb['min'][i] for i in range(3)]}))
    if ob.type=='ARMATURE':
        print(json.dumps({'name':ob.name,'loc':list(ob.location),'scale':list(ob.scale)}))
        for b in ob.data.bones:
            print('BONE',b.name,'head',list(b.head_local),'tail',list(b.tail_local))
