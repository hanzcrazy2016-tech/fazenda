import bpy, json
bpy.ops.wm.open_mainfile(filepath=r"C:\Users\maico\Documents\person_clean.blend")
print([(o.name,o.type,o.parent.name if o.parent else None) for o in bpy.data.objects])
print([a.name for a in bpy.data.actions])
