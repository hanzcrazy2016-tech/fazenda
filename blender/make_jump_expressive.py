import bpy, math
from mathutils import Euler

BLEND = r"C:\Users\maico\Documents\person_clean.blend"
GLB_OUT = r"D:\Opencode\Games\Fazenda\assets\models\person.glb"

bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
for pb in arm.pose.bones:
    pb.rotation_mode = 'QUATERNION'

def pbone(n): return arm.pose.bones.get(n)
def clear_pose():
    for pb in arm.pose.bones:
        pb.location = (0,0,0); pb.rotation_quaternion = (1,0,0,0); pb.scale = (1,1,1)
def rot(name,x=0,y=0,z=0):
    pb=pbone(name)
    if not pb: return
    pb.rotation_quaternion = Euler((math.radians(x),math.radians(y),math.radians(z)),'XYZ').to_quaternion()
def loc(name,x=0,y=0,z=0):
    pb=pbone(name)
    if not pb: return
    pb.location=(x,y,z)
def kf(frame):
    for pb in arm.pose.bones:
        pb.keyframe_insert(data_path="location", frame=frame)
        pb.keyframe_insert(data_path="rotation_quaternion", frame=frame)
def get_fcurves(act):
    if hasattr(act,'fcurves') and len(act.fcurves): return list(act.fcurves)
    fcurves=[]
    try:
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags: fcurves.extend(list(cb.fcurves))
    except Exception as e: print('FCURVE ERR',e)
    return fcurves
def finalize(act,start,end,loop=True):
    for fc in get_fcurves(act):
        for kp in fc.keyframe_points: kp.interpolation='LINEAR'
        if loop:
            if not any(m.type=='CYCLES' for m in fc.modifiers):
                fc.modifiers.new('CYCLES')
    try:
        act.frame_start=start; act.frame_end=end; act.use_frame_range=True
    except Exception: pass
def ensure_action(name):
    old=bpy.data.actions.get(name)
    if old: bpy.data.actions.remove(old)
    if not arm.animation_data: arm.animation_data_create()
    act=bpy.data.actions.new(name); act.use_fake_user=True; arm.animation_data.action=act
    return act

# ---- JumpStart: crouch/anticipation ----
act = ensure_action('JumpStart')
clear_pose()
# slight pre-stance
rot('spine',2,0,0); rot('head',-1,0,0)
rot('L_upperleg',-5,0,1); rot('L_lowerleg',10,0,0); rot('L_foot',-5,0,0)
rot('R_upperleg',-5,0,-1); rot('R_lowerleg',10,0,0); rot('R_foot',-5,0,0)
rot('L_upperarm',5,0,2); rot('L_lowerarm',-5,0,0)
rot('R_upperarm',5,0,-2); rot('R_lowerarm',-5,0,0)
kf(1)
# deep crouch
clear_pose()
loc('root',0,0,-0.08)
rot('spine',18,0,0); rot('head',-8,0,0)
rot('L_upperleg',-45,0,4); rot('L_lowerleg',75,0,0); rot('L_foot',-22,0,0)
rot('R_upperleg',-45,0,-4); rot('R_lowerleg',75,0,0); rot('R_foot',-22,0,0)
rot('L_upperarm',25,0,8); rot('L_lowerarm',-35,0,0)
rot('R_upperarm',25,0,-8); rot('R_lowerarm',-35,0,0)
kf(4)
# launch extension
clear_pose()
loc('root',0,0,0.04)
rot('spine',-8,0,0); rot('head',5,0,0)
rot('L_upperleg',-20,0,3); rot('L_lowerleg',20,0,0); rot('L_foot',15,0,0)
rot('R_upperleg',-12,0,-3); rot('R_lowerleg',14,0,0); rot('R_foot',12,0,0)
rot('L_upperarm',-70,0,18); rot('L_lowerarm',-15,0,0)
rot('R_upperarm',-70,0,-18); rot('R_lowerarm',-15,0,0)
kf(7)
finalize(act,1,7,loop=False)

# ---- Jump: expressive air ----
act = ensure_action('Jump')
clear_pose()
loc('root',0,0,0.03)
rot('spine',-4,0,0); rot('head',3,0,0)
rot('L_upperleg',-35,0,5); rot('L_lowerleg',65,0,0); rot('L_foot',-18,0,0)
rot('R_upperleg',-15,0,-5); rot('R_lowerleg',45,0,0); rot('R_foot',-12,0,0)
rot('L_upperarm',-75,0,20); rot('L_lowerarm',-20,0,0)
rot('R_upperarm',-65,0,-20); rot('R_lowerarm',-20,0,0)
kf(1)
clear_pose()
loc('root',0,0,0.045)
rot('spine',-2,0,0); rot('head',2,0,0)
rot('L_upperleg',-40,0,6); rot('L_lowerleg',70,0,0); rot('L_foot',-20,0,0)
rot('R_upperleg',-10,0,-6); rot('R_lowerleg',35,0,0); rot('R_foot',-8,0,0)
rot('L_upperarm',-80,0,22); rot('L_lowerarm',-18,0,0)
rot('R_upperarm',-70,0,-22); rot('R_lowerarm',-18,0,0)
kf(5)
clear_pose()
loc('root',0,0,0.03)
rot('spine',-4,0,0); rot('head',3,0,0)
rot('L_upperleg',-35,0,5); rot('L_lowerleg',65,0,0); rot('L_foot',-18,0,0)
rot('R_upperleg',-15,0,-5); rot('R_lowerleg',45,0,0); rot('R_foot',-12,0,0)
rot('L_upperarm',-75,0,20); rot('L_lowerarm',-20,0,0)
rot('R_upperarm',-65,0,-20); rot('R_lowerarm',-20,0,0)
kf(10)
finalize(act,1,9,loop=True)

# ---- Fall: more expressive descent ----
act = ensure_action('Fall')
clear_pose()
loc('root',0,0,0.0)
rot('spine',6,0,0); rot('head',-4,0,0)
rot('L_upperleg',-18,0,4); rot('L_lowerleg',35,0,0); rot('L_foot',12,0,0)
rot('R_upperleg',-8,0,-4); rot('R_lowerleg',25,0,0); rot('R_foot',10,0,0)
rot('L_upperarm',-10,0,35); rot('L_lowerarm',-15,0,0)
rot('R_upperarm',-10,0,-35); rot('R_lowerarm',-15,0,0)
kf(1)
clear_pose()
loc('root',0,0,-0.01)
rot('spine',8,0,0); rot('head',-5,0,0)
rot('L_upperleg',-15,0,4); rot('L_lowerleg',30,0,0); rot('L_foot',14,0,0)
rot('R_upperleg',-10,0,-4); rot('R_lowerleg',28,0,0); rot('R_foot',12,0,0)
rot('L_upperarm',-5,0,38); rot('L_lowerarm',-18,0,0)
rot('R_upperarm',-5,0,-38); rot('R_lowerarm',-18,0,0)
kf(5)
clear_pose()
loc('root',0,0,0.0)
rot('spine',6,0,0); rot('head',-4,0,0)
rot('L_upperleg',-18,0,4); rot('L_lowerleg',35,0,0); rot('L_foot',12,0,0)
rot('R_upperleg',-8,0,-4); rot('R_lowerleg',25,0,0); rot('R_foot',10,0,0)
rot('L_upperarm',-10,0,35); rot('L_lowerarm',-15,0,0)
rot('R_upperarm',-10,0,-35); rot('R_lowerarm',-15,0,0)
kf(10)
finalize(act,1,9,loop=True)

idle=bpy.data.actions.get('Idle')
if idle: arm.animation_data.action=idle
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
bpy.ops.export_scene.gltf(filepath=GLB_OUT, export_format='GLB', export_animations=True, export_skins=True)
print('ACTIONS', [a.name for a in bpy.data.actions])
print('DONE')
