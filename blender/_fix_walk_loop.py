import bpy, math
from mathutils import Euler

BLEND = r"C:\Users\maico\Documents\person_clean.blend"
GLB_OUT = r"D:\Opencode\Games\Fazenda\assets\models\person.glb"
bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = next(o for o in bpy.data.objects if o.type=='ARMATURE')
old = bpy.data.actions.get('Walk')
if old: bpy.data.actions.remove(old)
if not arm.animation_data: arm.animation_data_create()
act = bpy.data.actions.new('Walk')
act.use_fake_user = True
arm.animation_data.action = act
act.frame_range = (1, 24)

for pb in arm.pose.bones:
    pb.rotation_mode = 'QUATERNION'

def pbone(n): return arm.pose.bones.get(n)
def clear_pose():
    for pb in arm.pose.bones:
        pb.location=(0,0,0); pb.rotation_quaternion=(1,0,0,0); pb.scale=(1,1,1)
def kf(frame):
    for pb in arm.pose.bones:
        pb.keyframe_insert(data_path='location', frame=frame)
        pb.keyframe_insert(data_path='rotation_quaternion', frame=frame)
def rot(name,x=0,y=0,z=0):
    pb=pbone(name)
    if not pb: return
    pb.rotation_quaternion = Euler((math.radians(x),math.radians(y),math.radians(z)),'XYZ').to_quaternion()
def loc(name,x=0,y=0,z=0):
    pb=pbone(name)
    if not pb: return
    pb.location=(x,y,z)

def pose(frame, phase):
    clear_pose()
    if phase==0: # L forward
        loc('root',0,0,-0.005); rot('spine',3,0,-2); rot('head',-2,0,1)
        rot('L_upperleg',-22,0,0); rot('L_lowerleg',28,0,0); rot('L_foot',-6,0,0)
        rot('R_upperleg',18,0,0);  rot('R_lowerleg',8,0,0);  rot('R_foot',4,0,0)
        rot('L_upperarm',18,0,0); rot('L_lowerarm',-12,0,0)
        rot('R_upperarm',-18,0,0); rot('R_lowerarm',-12,0,0)
    elif phase==1: # pass
        loc('root',0,0,0.012); rot('spine',2,0,0); rot('head',-1,0,0)
        rot('L_upperleg',-2,0,0); rot('L_lowerleg',6,0,0); rot('L_foot',0,0,0)
        rot('R_upperleg',2,0,0);  rot('R_lowerleg',22,0,0); rot('R_foot',-12,0,0)
        rot('L_upperarm',5,0,0); rot('L_lowerarm',-8,0,0)
        rot('R_upperarm',-5,0,0); rot('R_lowerarm',-8,0,0)
    elif phase==2: # R forward
        loc('root',0,0,-0.005); rot('spine',3,0,2); rot('head',-2,0,-1)
        rot('L_upperleg',18,0,0); rot('L_lowerleg',8,0,0);  rot('L_foot',4,0,0)
        rot('R_upperleg',-22,0,0); rot('R_lowerleg',28,0,0); rot('R_foot',-6,0,0)
        rot('L_upperarm',-18,0,0); rot('L_lowerarm',-12,0,0)
        rot('R_upperarm',18,0,0); rot('R_lowerarm',-12,0,0)
    elif phase==3: # pass
        loc('root',0,0,0.012); rot('spine',2,0,0); rot('head',-1,0,0)
        rot('L_upperleg',2,0,0); rot('L_lowerleg',22,0,0); rot('L_foot',-12,0,0)
        rot('R_upperleg',-2,0,0); rot('R_lowerleg',6,0,0); rot('R_foot',0,0,0)
        rot('L_upperarm',-5,0,0); rot('L_lowerarm',-8,0,0)
        rot('R_upperarm',5,0,0); rot('R_lowerarm',-8,0,0)
    kf(frame)

# key at 1,7,13,19 and DO NOT key 25 same as 1; let glTF/Godot loop to frame 1
pose(1,0); pose(7,1); pose(13,2); pose(19,3)

# set fcurves linear and cyclic modifier
fcurves=[]
if hasattr(act,'fcurves') and len(act.fcurves): fcurves=list(act.fcurves)
else:
    for layer in act.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                fcurves.extend(list(cb.fcurves))
for fc in fcurves:
    for kp in fc.keyframe_points: kp.interpolation='LINEAR'
    # add cycles modifier for seamless loop
    if not any(m.type=='CYCLES' for m in fc.modifiers):
        fc.modifiers.new('CYCLES')
    for m in fc.modifiers:
        if m.type=='CYCLES':
            m.mode_before='REPEAT_OFFSET' if fc.data_path.endswith('location') else 'REPEAT'
            m.mode_after='REPEAT_OFFSET' if fc.data_path.endswith('location') else 'REPEAT'

# Also set scene/action range
act.frame_start = 1
act.frame_end = 24
# make idle active
idle=bpy.data.actions.get('Idle')
if idle: arm.animation_data.action=idle
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
bpy.ops.export_scene.gltf(filepath=GLB_OUT, export_format='GLB', export_animations=True, export_skins=True, export_animation_mode='ACTIONS')
print('ok')
