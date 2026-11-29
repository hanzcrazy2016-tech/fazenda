import bpy, json, mathutils
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=r"D:\Opencode\Games\Fazenda\assets\models\person.glb")
for ob in bpy.data.objects:
    o={"name":ob.name,"type":ob.type,"parent":ob.parent.name if ob.parent else None,"loc":list(ob.location)}
    if ob.type=='MESH':
        cs=[ob.matrix_world @ mathutils.Vector(c) for c in ob.bound_box]
        xs=[c.x for c in cs]; ys=[c.y for c in cs]; zs=[c.z for c in cs]
        o["bb"]=[[min(xs),min(ys),min(zs)],[max(xs),max(ys),max(zs)]]
    print(json.dumps(o))
print("ACTIONS",[a.name for a in bpy.data.actions])
