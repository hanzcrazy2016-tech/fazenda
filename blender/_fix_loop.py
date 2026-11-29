import bpy
BLEND_IN = r"C:\Users\maico\Documents\person_clean.blend"
BLEND_OUT = r"C:\Users\maico\Documents\person_clean.blend"
GLB_OUT = r"D:\Opencode\Games\Fazenda\assets\models\person.glb"
bpy.ops.wm.open_mainfile(filepath=BLEND_IN)
for act in bpy.data.actions:
    # set loop for all fcurves keyframes
    fcurves = []
    if hasattr(act, 'fcurves') and len(act.fcurves):
        fcurves = list(act.fcurves)
    else:
        try:
            for layer in act.layers:
                for strip in layer.strips:
                    for cb in strip.channelbags:
                        fcurves.extend(list(cb.fcurves))
        except Exception as e:
            print('layer err', e)
    print(act.name, 'fcurves', len(fcurves), 'range', act.frame_range[:])
    # also ensure action uses cyclic extrapolation in NLA not needed; glTF uses loop mode on import usually, but set
    for fc in fcurves:
        for m in fc.modifiers:
            if m.type == 'CYCLES':
                pass
        # ensure linear interp
        for kp in fc.keyframe_points:
            kp.interpolation = 'LINEAR'
    # set manual frame range for walk? Godot import reads it
bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
bpy.ops.export_scene.gltf(filepath=GLB_OUT, export_format='GLB', export_animations=True, export_skins=True)
print('ok')
