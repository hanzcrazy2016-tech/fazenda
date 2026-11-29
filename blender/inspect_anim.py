import bpy, json
BLEND = r"C:\Users\maico\Documents\person_animated.blend"
bpy.ops.wm.open_mainfile(filepath=BLEND)
out = {}
out['actions'] = []
for a in bpy.data.actions:
    info = {'name': a.name, 'frame_range': list(a.frame_range) if hasattr(a,'frame_range') else None}
    # fcurves
    fcs = []
    if hasattr(a,'fcurves'):
        fcs = list(a.fcurves)
    info['fcurves_count'] = len(fcs)
    info['has_layers'] = hasattr(a,'layers')
    if hasattr(a,'layers'):
        info['layers'] = len(a.layers)
        try:
            for li,layer in enumerate(a.layers):
                for si,strip in enumerate(layer.strips):
                    for ci,cb in enumerate(strip.channelbags):
                        info.setdefault('channelbags',0)
                        info['channelbags'] += 1
                        info['channelbag_fcurves'] = info.get('channelbag_fcurves',0)+len(cb.fcurves)
        except Exception as e:
            info['layer_err']=str(e)
    out['actions'].append(info)
# armature
for ob in bpy.data.objects:
    if ob.type=='ARMATURE':
        ad = ob.animation_data
        out['arm'] = ob.name
        out['active_action'] = ad.action.name if ad and ad.action else None
        out['nla_tracks'] = []
        if ad and ad.nla_tracks:
            for t in ad.nla_tracks:
                out['nla_tracks'].append({'name':t.name,'strips':[s.name for s in t.strips]})
print(json.dumps(out, indent=2))
