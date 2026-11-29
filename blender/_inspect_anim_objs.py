import bpy, json
bpy.ops.wm.open_mainfile(filepath=r"C:\Users\maico\Documents\person_animated.blend")
objs=[]
for ob in bpy.data.objects:
    objs.append({"name":ob.name,"type":ob.type,"parent":ob.parent.name if ob.parent else None,"hide":ob.hide_viewport})
print(json.dumps(objs))
