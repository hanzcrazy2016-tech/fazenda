import bpy, math
from mathutils import Euler

BLEND_IN = r"C:\Users\maico\Documents\person_clean.blend"
BLEND_OUT = r"C:\Users\maico\Documents\person_clean.blend"
GLB_OUT = r"D:\Opencode\Games\Fazenda\assets\models\person.glb"

bpy.ops.wm.open_mainfile(filepath=BLEND_IN)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')

# Remove old Walk
old = bpy.data.actions.get("Walk")
if old:
    bpy.data.actions.remove(old)

if not arm.animation_data:
    arm.animation_data_create()
act = bpy.data.actions.new("Walk")
act.use_fake_user = True
arm.animation_data.action = act

for pb in arm.pose.bones:
    pb.rotation_mode = 'QUATERNION'

def pbone(n):
    return arm.pose.bones.get(n)

def clear_pose():
    for pb in arm.pose.bones:
        pb.location = (0, 0, 0)
        pb.rotation_quaternion = (1, 0, 0, 0)
        pb.scale = (1, 1, 1)

def kf(frame):
    for pb in arm.pose.bones:
        pb.keyframe_insert(data_path="location", frame=frame)
        pb.keyframe_insert(data_path="rotation_quaternion", frame=frame)

def rot(name, x=0, y=0, z=0):
    pb = pbone(name)
    if not pb:
        return
    e = Euler((math.radians(x), math.radians(y), math.radians(z)), 'XYZ')
    pb.rotation_quaternion = e.to_quaternion()

def loc(name, x=0, y=0, z=0):
    pb = pbone(name)
    if not pb:
        return
    pb.location = (x, y, z)

# 24-frame walk cycle: 31,37,43,49,55(==31)
# phase 0: left leg forward, right leg back
# phase 1: passing (left down, right pushing)
# phase 2: right leg forward
# phase 3: passing
def pose(frame, phase):
    clear_pose()
    if phase == 0:
        loc('root', 0, 0, -0.005)
        rot('spine', 3, 0, -2)
        rot('head', -2, 0, 1)
        rot('L_hip', 0, 0, 1)
        rot('R_hip', 0, 0, 1)
        rot('L_upperleg', -22, 0, 0); rot('L_lowerleg', 28, 0, 0); rot('L_foot', -6, 0, 0)
        rot('R_upperleg', 18, 0, 0);  rot('R_lowerleg', 8, 0, 0);  rot('R_foot', 4, 0, 0)
        rot('L_shoulder', 0, 0, 1); rot('R_shoulder', 0, 0, 1)
        rot('L_upperarm', 18, 0, 0); rot('L_lowerarm', -12, 0, 0); rot('L_hand', 0, 0, 0)
        rot('R_upperarm', -18, 0, 0); rot('R_lowerarm', -12, 0, 0); rot('R_hand', 0, 0, 0)
    elif phase == 1:
        loc('root', 0, 0, 0.012)
        rot('spine', 2, 0, 0)
        rot('head', -1, 0, 0)
        rot('L_upperleg', -2, 0, 0); rot('L_lowerleg', 6, 0, 0); rot('L_foot', 0, 0, 0)
        rot('R_upperleg', 2, 0, 0);  rot('R_lowerleg', 22, 0, 0); rot('R_foot', -12, 0, 0)
        rot('L_upperarm', 5, 0, 0); rot('L_lowerarm', -8, 0, 0)
        rot('R_upperarm', -5, 0, 0); rot('R_lowerarm', -8, 0, 0)
    elif phase == 2:
        loc('root', 0, 0, -0.005)
        rot('spine', 3, 0, 2)
        rot('head', -2, 0, -1)
        rot('L_hip', 0, 0, -1)
        rot('R_hip', 0, 0, -1)
        rot('L_upperleg', 18, 0, 0); rot('L_lowerleg', 8, 0, 0);  rot('L_foot', 4, 0, 0)
        rot('R_upperleg', -22, 0, 0); rot('R_lowerleg', 28, 0, 0); rot('R_foot', -6, 0, 0)
        rot('L_shoulder', 0, 0, -1); rot('R_shoulder', 0, 0, -1)
        rot('L_upperarm', -18, 0, 0); rot('L_lowerarm', -12, 0, 0)
        rot('R_upperarm', 18, 0, 0); rot('R_lowerarm', -12, 0, 0)
    elif phase == 3:
        loc('root', 0, 0, 0.012)
        rot('spine', 2, 0, 0)
        rot('head', -1, 0, 0)
        rot('L_upperleg', 2, 0, 0); rot('L_lowerleg', 22, 0, 0); rot('L_foot', -12, 0, 0)
        rot('R_upperleg', -2, 0, 0); rot('R_lowerleg', 6, 0, 0); rot('R_foot', 0, 0, 0)
        rot('L_upperarm', -5, 0, 0); rot('L_lowerarm', -8, 0, 0)
        rot('R_upperarm', 5, 0, 0); rot('R_lowerarm', -8, 0, 0)
    kf(frame)

pose(31, 0)
pose(37, 1)
pose(43, 2)
pose(49, 3)
pose(55, 0)

# Linear interpolation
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
        print('FCURVE ERR', e)
for fc in fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = 'LINEAR'

print('fcurves', len(fcurves))
# Restore idle as active
idle = bpy.data.actions.get('Idle')
if idle:
    arm.animation_data.action = idle

bpy.ops.wm.save_as_mainfile(filepath=BLEND_OUT)
bpy.ops.export_scene.gltf(filepath=GLB_OUT, export_format='GLB', export_animations=True, export_skins=True)
print('DONE')
