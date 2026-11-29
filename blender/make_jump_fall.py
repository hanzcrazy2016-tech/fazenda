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
def finalize(act,start,end):
    for fc in get_fcurves(act):
        for kp in fc.keyframe_points: kp.interpolation='LINEAR'
    try:
        act.frame_start=start; act.frame_end=end; act.use_frame_range=True
    except Exception: pass
def ensure_action(name):
    old=bpy.data.actions.get(name)
    if old: bpy.data.actions.remove(old)
    if not arm.animation_data: arm.animation_data_create()
    act=bpy.data.actions.new(name); act.use_fake_user=True; arm.animation_data.action=act
    return act

# ---- Jump: launch/air pose, more dynamic ----
act = ensure_action('Jump')
# frame 1: takeoff feel
clear_pose()
loc('root',0,0,0.01)
rot('spine', -2,0,0); rot('head',2,0,0)
rot('L_upperleg', -18,0,3); rot('L_lowerleg',38,0,0); rot('L_foot',-12,0,0)
rot('R_upperleg', -8,0,-3); rot('R_lowerleg',28,0,0); rot('R_foot',-10,0,0)
rot('L_upperarm', -35,0,15); rot('L_lowerarm',-20,0,0)
rot('R_upperarm', -35,0,-15); rot('R_lowerarm',-20,0,0)
kf(1)
# frame 6: peak air
clear_pose()
loc('root',0,0,0.03)
rot('spine',1,0,0); rot('head',-1,0,0)
rot('L_upperleg', -22,0,4); rot('L_lowerleg',45,0,0); rot('L_foot',-15,0,0)
rot('R_upperleg', 5,0,-4); rot('R_lowerleg',18,0,0); rot('R_foot',5,0,0)
rot('L_upperarm', -55,0,20); rot('L_lowerarm',-25,0,0)
rot('R_upperarm', -45,0,-20); rot('R_lowerarm',-25,0,0)
kf(6)
# frame 12: loop back
clear_pose()
loc('root',0,0,0.01)
rot('spine', -2,0,0); rot('head',2,0,0)
rot('L_upperleg', -18,0,3); rot('L_lowerleg',38,0,0); rot('L_foot',-12,0,0)
rot('R_upperleg', -8,0,-3); rot('R_lowerleg',28,0,0); rot('R_foot',-10,0,0)
rot('L_upperarm', -35,0,15); rot('L_lowerarm',-20,0,0)
rot('R_upperarm', -35,0,-15); rot('R_lowerarm',-20,0,0)
kf(12)
finalize(act,1,11)

# ---- Fall: descending pose ----
act = ensure_action('Fall')
clear_pose()
loc('root',0,0,0.0)
rot('spine',4,0,0); rot('head',-3,0,0)
rot('L_upperleg', -10,0,3); rot('L_lowerleg',20,0,0); rot('L_foot',8,0,0)
rot('R_upperleg', -4,0,-3); rot('R_lowerleg',14,0,0); rot('R_foot',6,0,0)
rot('L_upperarm', -15,0,25); rot('L_lowerarm',-10,0,0)
rot('R_upperarm', -15,0,-25); rot('R_lowerarm',-10,0,0)
kf(1)
clear_pose()
loc('root',0,0,-0.01)
rot('spine',5,0,0); rot('head',-4,0,0)
rot('L_upperleg', -8,0,3); rot('L_lowerleg',18,0,0); rot('L_foot',10,0,0)
rot('R_upperleg', -6,0,-3); rot('R_lowerleg',16,0,0); rot('R_foot',8,0,0)
rot('L_upperarm', -12,0,28); rot('L_lowerarm',-12,0,0)
rot('R_upperarm', -12,0,-28); rot('R_lowerarm',-12,0,0)
kf(6)
clear_pose()
loc('root',0,0,0.0)
rot('spine',4,0,0); rot('head',-3,0,0)
rot('L_upperleg', -10,0,3); rot('L_lowerleg',20,0,0); rot('L_foot',8,0,0)
rot('R_upperleg', -4,0,-3); rot('R_lowerleg',14,0,0); rot('R_foot',6,0,0)
rot('L_upperarm', -15,0,25); rot('L_lowerarm',-10,0,0)
rot('R_upperarm', -15,0,-25); rot('R_lowerarm',-10,0,0)
kf(12)
finalize(act,1,11)

idle=bpy.data.actions.get('Idle')
if idle: arm.animation_data.action=idle
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
bpy.ops.export_scene.gltf(filepath=GLB_OUT, export_format='GLB', export_animations=True, export_skins=True)
print('ACTIONS', [a.name for a in bpy.data.actions])
print('DONE')
