import bpy, math
from mathutils import Euler

BLEND = r"C:\Users\maico\Documents\person_clean.blend"
GLB_OUT = r"D:\Opencode\Games\Fazenda\assets\models\person.glb"

bpy.ops.wm.open_mainfile(filepath=BLEND)
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')

# Replace Walk action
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


# 24-frame walk cycle, seamless: frame 25 == frame 1
# Phases: contact L, down, passing, up, contact R, down, passing, up, contact L
# Bones available: root,spine,head,hat,L/R_shoulder,L/R_upperarm,L/R_lowerarm,L/R_hand,
# L/R_hip,L/R_upperleg,L/R_lowerleg,L/R_foot

def pose_contact_l(frame):
    clear_pose()
    loc('root', 0, 0, -0.010)
    rot('spine', 4, 0, -2.5)
    rot('head', -2.5, 0, 1.5)
    rot('L_upperleg', -24, 0, 0)
    rot('L_lowerleg', 10, 0, 0)
    rot('L_foot', 10, 0, 0)
    rot('R_upperleg', 20, 0, 0)
    rot('R_lowerleg', 6, 0, 0)
    rot('R_foot', -8, 0, 0)
    rot('L_upperarm', 22, 0, 4)
    rot('L_lowerarm', -14, 0, 0)
    rot('R_upperarm', -22, 0, -4)
    rot('R_lowerarm', -14, 0, 0)
    kf(frame)


def pose_down_l(frame):
    clear_pose()
    loc('root', 0, 0, -0.025)
    rot('spine', 5, 0, -1.5)
    rot('head', -3, 0, 1)
    rot('L_upperleg', -14, 0, 0)
    rot('L_lowerleg', 24, 0, 0)
    rot('L_foot', -2, 0, 0)
    rot('R_upperleg', 12, 0, 0)
    rot('R_lowerleg', 18, 0, 0)
    rot('R_foot', -14, 0, 0)
    rot('L_upperarm', 14, 0, 3)
    rot('L_lowerarm', -18, 0, 0)
    rot('R_upperarm', -14, 0, -3)
    rot('R_lowerarm', -18, 0, 0)
    kf(frame)


def pose_pass_l(frame):
    clear_pose()
    loc('root', 0, 0, 0.008)
    rot('spine', 3, 0, 0)
    rot('head', -2, 0, 0)
    rot('L_upperleg', 4, 0, 0)
    rot('L_lowerleg', 8, 0, 0)
    rot('L_foot', 0, 0, 0)
    rot('R_upperleg', -8, 0, 0)
    rot('R_lowerleg', 34, 0, 0)
    rot('R_foot', -10, 0, 0)
    rot('L_upperarm', -4, 0, 0)
    rot('L_lowerarm', -10, 0, 0)
    rot('R_upperarm', 4, 0, 0)
    rot('R_lowerarm', -10, 0, 0)
    kf(frame)


def pose_up_l(frame):
    clear_pose()
    loc('root', 0, 0, 0.018)
    rot('spine', 2.5, 0, 1.5)
    rot('head', -1.5, 0, -1)
    rot('L_upperleg', 14, 0, 0)
    rot('L_lowerleg', 6, 0, 0)
    rot('L_foot', 4, 0, 0)
    rot('R_upperleg', -20, 0, 0)
    rot('R_lowerleg', 22, 0, 0)
    rot('R_foot', 4, 0, 0)
    rot('L_upperarm', -14, 0, -2)
    rot('L_lowerarm', -10, 0, 0)
    rot('R_upperarm', 14, 0, 2)
    rot('R_lowerarm', -10, 0, 0)
    kf(frame)


def pose_contact_r(frame):
    clear_pose()
    loc('root', 0, 0, -0.010)
    rot('spine', 4, 0, 2.5)
    rot('head', -2.5, 0, -1.5)
    rot('L_upperleg', 20, 0, 0)
    rot('L_lowerleg', 6, 0, 0)
    rot('L_foot', -8, 0, 0)
    rot('R_upperleg', -24, 0, 0)
    rot('R_lowerleg', 10, 0, 0)
    rot('R_foot', 10, 0, 0)
    rot('L_upperarm', -22, 0, -4)
    rot('L_lowerarm', -14, 0, 0)
    rot('R_upperarm', 22, 0, 4)
    rot('R_lowerarm', -14, 0, 0)
    kf(frame)


def pose_down_r(frame):
    clear_pose()
    loc('root', 0, 0, -0.025)
    rot('spine', 5, 0, 1.5)
    rot('head', -3, 0, -1)
    rot('L_upperleg', 12, 0, 0)
    rot('L_lowerleg', 18, 0, 0)
    rot('L_foot', -14, 0, 0)
    rot('R_upperleg', -14, 0, 0)
    rot('R_lowerleg', 24, 0, 0)
    rot('R_foot', -2, 0, 0)
    rot('L_upperarm', -14, 0, -3)
    rot('L_lowerarm', -18, 0, 0)
    rot('R_upperarm', 14, 0, 3)
    rot('R_lowerarm', -18, 0, 0)
    kf(frame)


def pose_pass_r(frame):
    clear_pose()
    loc('root', 0, 0, 0.008)
    rot('spine', 3, 0, 0)
    rot('head', -2, 0, 0)
    rot('L_upperleg', -8, 0, 0)
    rot('L_lowerleg', 34, 0, 0)
    rot('L_foot', -10, 0, 0)
    rot('R_upperleg', 4, 0, 0)
    rot('R_lowerleg', 8, 0, 0)
    rot('R_foot', 0, 0, 0)
    rot('L_upperarm', 4, 0, 0)
    rot('L_lowerarm', -10, 0, 0)
    rot('R_upperarm', -4, 0, 0)
    rot('R_lowerarm', -10, 0, 0)
    kf(frame)


def pose_up_r(frame):
    clear_pose()
    loc('root', 0, 0, 0.018)
    rot('spine', 2.5, 0, -1.5)
    rot('head', -1.5, 0, 1)
    rot('L_upperleg', -20, 0, 0)
    rot('L_lowerleg', 22, 0, 0)
    rot('L_foot', 4, 0, 0)
    rot('R_upperleg', 14, 0, 0)
    rot('R_lowerleg', 6, 0, 0)
    rot('R_foot', 4, 0, 0)
    rot('L_upperarm', 14, 0, 2)
    rot('L_lowerarm', -10, 0, 0)
    rot('R_upperarm', -14, 0, -2)
    rot('R_lowerarm', -10, 0, 0)
    kf(frame)


# Keyframes: 1,4,7,10,13,16,19,22,25(same as 1)
pose_contact_l(1)
pose_down_l(4)
pose_pass_l(7)
pose_up_l(10)
pose_contact_r(13)
pose_down_r(16)
pose_pass_r(19)
pose_up_r(22)
pose_contact_l(25)

# Set action frame range to 1-24 for seamless loop
try:
    act.frame_start = 1
    act.frame_end = 24
    act.use_frame_range = True
except Exception:
    pass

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

# Restore Idle as active for viewport/export sanity
idle = bpy.data.actions.get('Idle')
if idle:
    arm.animation_data.action = idle

bpy.ops.wm.save_as_mainfile(filepath=BLEND)
bpy.ops.export_scene.gltf(
    filepath=GLB_OUT,
    export_format='GLB',
    export_animations=True,
    export_skins=True,
)
print('DONE fcurves', len(fcurves))
